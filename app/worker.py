"""Worker runtime entrypoint (``python -m app.worker``).

M0.1 scope: a connectivity + graceful-shutdown skeleton only. It configures
logging, verifies Redis and PostgreSQL connectivity, logs readiness, and idles
until signalled. The Redis queue consumer and the DB-backed run state-machine
(ADR-0014) arrive in M1; per-task RLS context (ADR-0015) arrives in M0.2.

This is a real, minimal runtime — not a placeholder. It intentionally does no job
processing yet, because that functionality belongs to later milestones.
"""

from __future__ import annotations

import asyncio
import logging
import signal
import uuid
from collections.abc import Awaitable, Callable
from typing import TypeVar

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.logging import configure_logging, run_id_var
from app.store.engine import check_database, get_engine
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
    """Execute a unit of work under the tenant context from **trusted job data**.

    The org id comes from the job payload (not a client). This is the exact
    mechanism a pipeline task will use in M1 — RLS applies identically to the
    worker and the API (ADR-0014, ADR-0015).
    """
    token = run_id_var.set(run_id)
    try:
        async with tenant_session(org_id=org_id) as session:
            return await work(session)
    finally:
        run_id_var.reset(token)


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

    try:
        await stop.wait()
    finally:
        logger.info("worker shutting down")
        await get_engine().dispose()
        await get_redis().aclose()


def main() -> None:
    """Run the worker until interrupted."""
    asyncio.run(_run())


if __name__ == "__main__":
    main()
