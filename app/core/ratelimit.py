"""Redis fixed-window rate limiter (per-IP pre-auth, per-user/org authenticated).

Minimal and dependency-light (ADR-0013); enough for M0.2. Not a distributed
token-bucket — a fixed window keyed by minute — which is sufficient here.
"""

from __future__ import annotations

import time

from app.store.redis import get_redis


async def check_rate_limit(key: str, limit: int, window_seconds: int = 60) -> tuple[bool, int]:
    """Return (allowed, retry_after_seconds). Increments the current window counter."""
    window = int(time.time() // window_seconds)
    bucket = f"rl:{key}:{window}"
    redis = get_redis()
    count = int(await redis.incr(bucket))
    if count == 1:
        await redis.expire(bucket, window_seconds)
    if count > limit:
        return False, window_seconds
    return True, 0
