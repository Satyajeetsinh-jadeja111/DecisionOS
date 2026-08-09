"""Helpers to seed tenants directly as the OWNER role (bypassing RLS for setup)."""

from __future__ import annotations

import uuid

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool
from uuid6 import uuid7

from app.core.config import get_settings


async def seed_org(name: str) -> tuple[uuid.UUID, uuid.UUID]:
    """Insert an org + owner user + membership as the superuser. Returns (org_id, user_id)."""
    engine = create_async_engine(get_settings().database_migration_url, poolclass=NullPool)
    org_id, user_id = uuid7(), uuid7()
    try:
        async with engine.connect() as conn:
            await conn.execute(
                text("INSERT INTO organization (id, name) VALUES (:o, :n)"),
                {"o": str(org_id), "n": name},
            )
            await conn.execute(
                text('INSERT INTO "user" (id, email, name) VALUES (:u, :e, :n)'),
                {"u": str(user_id), "e": f"{org_id}@example.com", "n": name},
            )
            await conn.execute(
                text(
                    "INSERT INTO membership (id, org_id, user_id, role) "
                    "VALUES (:m, :o, :u, 'owner')"
                ),
                {"m": str(uuid7()), "o": str(org_id), "u": str(user_id)},
            )
            await conn.commit()
    finally:
        await engine.dispose()
    return org_id, user_id
