"""Integration test harness.

Runs against a real PostgreSQL + Redis provided via env vars (locally or CI
services). The blueprint calls for testcontainers; where Docker is unavailable the
same tests run against an externally-provided database (see the M0.2 dev-log note).
If no database is reachable, the whole integration suite skips cleanly.
"""

from __future__ import annotations

import asyncio
from collections.abc import Iterator

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import get_settings


async def _reset_schema() -> None:
    engine = create_async_engine(get_settings().database_migration_url, poolclass=NullPool)
    try:
        async with engine.connect() as conn:
            await conn.execute(text("DROP SCHEMA IF EXISTS public CASCADE"))
            await conn.execute(text("CREATE SCHEMA public"))
            await conn.commit()
    finally:
        await engine.dispose()


@pytest.fixture(scope="session", autouse=True)
def _database() -> Iterator[None]:
    try:
        asyncio.run(_reset_schema())
    except Exception as exc:
        pytest.skip(f"no integration database available: {exc}", allow_module_level=False)
    command.upgrade(Config("alembic.ini"), "head")
    yield


@pytest.fixture(autouse=True)
def _fresh_datastore_clients() -> Iterator[None]:
    """Clear cached settings/engine/redis before each test so connections bind to the
    test's own event loop (with NullPool, none are reused across loops) and per-test
    env overrides take effect."""
    from app.core.config import get_settings
    from app.store.engine import get_engine
    from app.store.redis import get_redis

    for cached in (get_settings, get_engine, get_redis):
        cached.cache_clear()
    # Flush Redis (queue + inflight + rate-limit buckets) with a short-lived SYNC
    # client so each test starts from a clean transport — no stale run jobs leak
    # across tests. Loop-free, so it never interferes with the test's event loop.
    _flush_redis_sync()
    yield
    for cached in (get_settings, get_engine, get_redis):
        cached.cache_clear()


def _flush_redis_sync() -> None:
    import redis as _redis

    from app.core.config import Settings

    try:
        client = _redis.from_url(Settings().redis_url)
        client.flushdb()
        client.close()
    except Exception:  # if Redis is unavailable the integration suite skips anyway
        pass


@pytest.fixture
def client() -> Iterator[TestClient]:
    from app.main import app

    with TestClient(app) as test_client:
        yield test_client
