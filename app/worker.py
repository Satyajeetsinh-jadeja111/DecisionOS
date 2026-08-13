"""Worker runtime entrypoint (``python -m app.worker``).

Consumes run jobs from the Redis queue and executes the pipeline state machine
(ADR-0014) under the tenant context carried in the (trusted) job payload. A periodic
**reaper** requeues runs that stalled past the stage timeout, resuming them from
their last checkpoint. The DB is the source of truth; Redis is only transport.

Runtime connects as the non-privileged app role (RLS applies to the worker exactly
as to the API). The Gemini SDK is never imported here — all model access goes
through ``app.llm_gateway``.
"""

from __future__ import annotations

import asyncio
import contextlib
import logging
import signal
import uuid
from collections.abc import Awaitable, Callable
from typing import TypeVar

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.logging import configure_logging, run_id_var
from app.pipeline.runner import execute_run
from app.store.engine import check_database, get_engine
from app.store.queue import dequeue_run, mark_done, reap_stuck
from app.store.redis import check_redis, get_redis
from app.store.session import tenant_session

logger = logging.getLogger("app.worker")

T = TypeVar("T")


async def run_in_tenant(
    org_id: uuid.UUID,
    work: Callable[[AsyncSession], Awaitable[T]],
    *,
    run_id: str | None = None,
) -> T:
    """Execute a unit of work under the tenant context from **trusted job data**."""
    token = run_id_var.set(run_id)
    try:
        async with tenant_session(org_id=org_id) as session:
            return await work(session)
    finally:
        run_id_var.reset(token)


async def process_one(timeout: int = 5) -> str | None:
    """Pop one queued run and execute it. Returns its final status, or None if idle.

    Used by the consumer loop and directly by integration tests (deterministic).
    """
    job = await dequeue_run(timeout=timeout)
    if job is None:
        return None
    run_id, org_id = job
    token = run_id_var.set(str(run_id))
    try:
        status = await execute_run(run_id, org_id)
    finally:
        run_id_var.reset(token)
    await mark_done(run_id, org_id)
    return status


async def _consumer(stop: asyncio.Event) -> None:
    while not stop.is_set():
        try:
            await process_one(timeout=2)
        except Exception:  # a bad job must not kill the consumer loop
            logger.exception("run processing failed")


async def _reaper(stop: asyncio.Event) -> None:
    timeout = get_settings().run_stage_timeout_seconds
    while not stop.is_set():
        try:
            requeued = await reap_stuck(timeout)
            if requeued:
                logger.info("reaper requeued %d stuck run(s)", len(requeued))
        except Exception:
            logger.exception("reaper pass failed")
        with contextlib.suppress(TimeoutError, asyncio.TimeoutError):
            await asyncio.wait_for(stop.wait(), timeout=timeout)


async def _run() -> None:
    settings = get_settings()
    configure_logging(level=settings.log_level, json_output=settings.log_json)

    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, stop.set)

    db_ok = await check_database(settings.readiness_timeout_seconds)
    redis_ok = await check_redis(settings.readiness_timeout_seconds)
    logger.info("worker started", extra={"database": db_ok, "redis": redis_ok})

    consumer = asyncio.create_task(_consumer(stop))
    reaper = asyncio.create_task(_reaper(stop))
    try:
        await stop.wait()
    finally:
        logger.info("worker shutting down")
        stop.set()
        for task in (consumer, reaper):
            task.cancel()
        await asyncio.gather(consumer, reaper, return_exceptions=True)
        await get_engine().dispose()
        await get_redis().aclose()


def main() -> None:
    """Run the worker until interrupted."""
    asyncio.run(_run())


if __name__ == "__main__":
    main()
