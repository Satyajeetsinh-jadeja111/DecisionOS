"""Async SQLAlchemy engine and a connectivity health check (ADR-0004..0006).

No ORM models or migrations here in M0.1 — only a lazily-created engine and a
``SELECT 1`` probe used by the readiness endpoint.
"""

from __future__ import annotations

import asyncio
from functools import lru_cache

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import get_settings


@lru_cache
def get_engine() -> AsyncEngine:
    """Return the cached async engine (connections are opened lazily on first use)."""
    settings = get_settings()
    if settings.db_pool_nullpool:
        # Used by the test harness so connections are never reused across event loops.
        return create_async_engine(settings.database_url, poolclass=NullPool)
    return create_async_engine(settings.database_url, pool_pre_ping=True)


async def check_database(timeout: float) -> bool:
    """Return ``True`` if ``SELECT 1`` succeeds within ``timeout`` seconds.

    A health probe must never raise, so all failures (unreachable host, missing
    driver, timeout) are reported as ``False``.
    """
    engine = get_engine()

    async def _probe() -> bool:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return True

    try:
        return await asyncio.wait_for(_probe(), timeout=timeout)
    except Exception:
        return False
