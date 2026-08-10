"""Decision repository (org-owned; org-RLS)."""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Decision


async def create(
    session: AsyncSession,
    *,
    org_id: uuid.UUID,
    domain_key: str,
    title: str,
    inputs: dict[str, Any],
    subject: dict[str, Any],
    status: str,
) -> Decision:
    decision = Decision(
        org_id=org_id,
        domain_key=domain_key,
        title=title,
        inputs=inputs,
        subject=subject,
        status=status,
    )
    session.add(decision)
    await session.flush()
    return decision


async def get(session: AsyncSession, decision_id: uuid.UUID) -> Decision | None:
    return await session.get(Decision, decision_id)


async def list_for_org(session: AsyncSession, org_id: uuid.UUID) -> list[Decision]:
    result = await session.execute(
        select(Decision)
        .where(Decision.org_id == org_id, Decision.deleted_at.is_(None))
        .order_by(Decision.created_at.desc())
    )
    return list(result.scalars().all())
