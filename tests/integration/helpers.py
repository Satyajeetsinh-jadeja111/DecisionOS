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


async def seed_run_graph(org_id: uuid.UUID) -> dict[str, uuid.UUID]:
    """Insert a decision→run→evidence/claim/claim_evidence/run_event graph as the
    OWNER (bypasses RLS), so RLS on the decision-side tables can be tested."""
    engine = create_async_engine(get_settings().database_migration_url, poolclass=NullPool)
    ids = {k: uuid7() for k in ("decision", "run", "evidence", "claim", "claim_evidence", "event")}
    try:
        async with engine.connect() as conn:
            await conn.execute(
                text(
                    "INSERT INTO decision (id, org_id, domain_key, title, inputs, subject, status) "
                    "VALUES (:i, :o, 'property', 't', '{}'::jsonb, '{}'::jsonb, 'ready')"
                ),
                {"i": str(ids["decision"]), "o": str(org_id)},
            )
            await conn.execute(
                text(
                    "INSERT INTO report_run (id, decision_id, org_id, status) "
                    "VALUES (:i, :d, :o, 'queued')"
                ),
                {"i": str(ids["run"]), "d": str(ids["decision"]), "o": str(org_id)},
            )
            await conn.execute(
                text(
                    "INSERT INTO evidence (id, run_id, org_id, statement) VALUES (:i, :r, :o, 's')"
                ),
                {"i": str(ids["evidence"]), "r": str(ids["run"]), "o": str(org_id)},
            )
            await conn.execute(
                text("INSERT INTO claim (id, run_id, org_id, statement) VALUES (:i, :r, :o, 'c')"),
                {"i": str(ids["claim"]), "r": str(ids["run"]), "o": str(org_id)},
            )
            await conn.execute(
                text(
                    "INSERT INTO claim_evidence (id, claim_id, evidence_id, org_id, relation) "
                    "VALUES (:i, :c, :e, :o, 'supports')"
                ),
                {
                    "i": str(ids["claim_evidence"]),
                    "c": str(ids["claim"]),
                    "e": str(ids["evidence"]),
                    "o": str(org_id),
                },
            )
            await conn.execute(
                text(
                    "INSERT INTO run_event (id, run_id, org_id, stage, level) "
                    "VALUES (:i, :r, :o, 'planning', 'info')"
                ),
                {"i": str(ids["event"]), "r": str(ids["run"]), "o": str(org_id)},
            )
            await conn.commit()
    finally:
        await engine.dispose()
    return ids
