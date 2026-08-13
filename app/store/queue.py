"""Redis-backed run queue + progress pub/sub (ADR-0013, ADR-0014).

The queue delivers work (run ids + trusted org context) to the worker; the pub/sub
channel streams live progress events to SSE subscribers. The DB remains the source
of truth — Redis is only transport, so a lost message is recovered by the reaper.
"""

from __future__ import annotations

import json
import time
import uuid

from app.core.config import get_settings
from app.store.redis import get_redis


def _channel(run_id: uuid.UUID) -> str:
    settings = get_settings()
    return f"{settings.run_events_channel_prefix}{run_id}:events"


def _inflight_key() -> str:
    return f"{get_settings().run_queue_key}:inflight"


async def enqueue_run(run_id: uuid.UUID, org_id: uuid.UUID) -> None:
    """Push a run job (trusted org context travels with the run id) + track in-flight."""
    payload = json.dumps({"run_id": str(run_id), "org_id": str(org_id)})
    redis = get_redis()
    await redis.lpush(get_settings().run_queue_key, payload)
    await redis.zadd(_inflight_key(), {f"{run_id}:{org_id}": _now()})


def _now() -> float:
    return time.time()


async def mark_done(run_id: uuid.UUID, org_id: uuid.UUID) -> None:
    """Remove a run from the in-flight set once it reaches a terminal state."""
    await get_redis().zrem(_inflight_key(), f"{run_id}:{org_id}")


async def reap_stuck(older_than_seconds: int) -> list[tuple[uuid.UUID, uuid.UUID]]:
    """Re-enqueue in-flight runs whose heartbeat is older than the timeout (ADR-0014).

    Uses a Redis in-flight set keyed by (run_id, org_id) — no cross-tenant DB scan,
    so the RLS boundary is never bypassed. The trusted org context comes from our own
    enqueue record. Returns the runs that were requeued.
    """
    cutoff = _now() - older_than_seconds
    redis = get_redis()
    members = await redis.zrangebyscore(_inflight_key(), min=0, max=cutoff)
    requeued: list[tuple[uuid.UUID, uuid.UUID]] = []
    for raw_member in members:
        member = str(raw_member)
        run_str, org_str = member.split(":", 1)
        run_id, org_id = uuid.UUID(run_str), uuid.UUID(org_str)
        await redis.lpush(
            get_settings().run_queue_key,
            json.dumps({"run_id": run_str, "org_id": org_str}),
        )
        await redis.zadd(_inflight_key(), {member: _now()})  # refresh heartbeat
        requeued.append((run_id, org_id))
    return requeued


async def dequeue_run(timeout: int = 5) -> tuple[uuid.UUID, uuid.UUID] | None:
    """Block up to ``timeout`` seconds for a job; return (run_id, org_id) or None."""
    result = await get_redis().brpop([get_settings().run_queue_key], timeout=timeout)
    if result is None:
        return None
    _key, raw = result
    data = json.loads(raw)
    return uuid.UUID(data["run_id"]), uuid.UUID(data["org_id"])


async def publish_event(run_id: uuid.UUID, event: dict[str, object]) -> None:
    """Publish a progress event to the run's SSE channel (best-effort transport)."""
    await get_redis().publish(_channel(run_id), json.dumps(event))


def event_channel(run_id: uuid.UUID) -> str:
    return _channel(run_id)
