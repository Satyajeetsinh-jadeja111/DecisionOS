"""Outcome repository (real-world feedback) — org-RLS. One outcome per run."""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Outcome


async def get_for_run(session: AsyncSession, run_id: uuid.UUID) -> Outcome | None:
    result = await session.execute(select(Outcome).where(Outcome.run_id == run_id))
    return result.scalar_one_or_none()


async def upsert(
    session: AsyncSession,
    *,
    run_id: uuid.UUID,
    org_id: uuid.UUID,
    followed: bool | None,
    result: str | None,
    would_repeat: bool | None,
    notes: str | None,
) -> Outcome:
    existing = await get_for_run(session, run_id)
    if existing is None:
        existing = Outcome(run_id=run_id, org_id=org_id)
        session.add(existing)
    existing.followed = followed
    existing.result = result
    existing.would_repeat = would_repeat
    existing.notes = notes
    await session.flush()
    return existing
