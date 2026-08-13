"""Run-event repository (append-only; INSERT/SELECT only) — org-RLS.

Run events power SSE progress streaming and run history. They are ordered by
``created_at`` (UUIDv7 PKs are also time-ordered, giving a stable secondary key).
"""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import RunEvent


async def append(
    session: AsyncSession,
    *,
    run_id: uuid.UUID,
    org_id: uuid.UUID,
    stage: str | None,
    level: str = "info",
    payload: dict[str, Any] | None = None,
) -> RunEvent:
    event = RunEvent(run_id=run_id, org_id=org_id, stage=stage, level=level, payload=payload)
    session.add(event)
    await session.flush()
    return event


async def list_for_run(session: AsyncSession, run_id: uuid.UUID) -> list[RunEvent]:
    result = await session.execute(
        select(RunEvent).where(RunEvent.run_id == run_id).order_by(RunEvent.created_at, RunEvent.id)
    )
    return list(result.scalars().all())
