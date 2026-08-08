"""Async Redis client and a connectivity health check (ADR-0013).

Redis backs the queue, cache, and rate-limit buckets in later milestones; M0.1
only needs a lazily-created client and a ``PING`` probe for readiness.
"""

from __future__ import annotations

import asyncio
from functools import lru_cache
from typing import Any

import redis.asyncio as aioredis

from app.core.config import get_settings


@lru_cache
def get_redis() -> aioredis.Redis:
    """Return the cached async Redis client (connections are opened lazily)."""
    settings = get_settings()
    client: aioredis.Redis = aioredis.from_url(settings.redis_url, decode_responses=True)
    return client


async def check_redis(timeout: float) -> bool:
    """Return ``True`` if Redis ``PING`` succeeds within ``timeout`` seconds.

    A health probe must never raise; failures are reported as ``False``.
    """
    client = get_redis()
    try:
        pong: Any = await asyncio.wait_for(client.ping(), timeout=timeout)
        return bool(pong)
    except Exception:
        return False
