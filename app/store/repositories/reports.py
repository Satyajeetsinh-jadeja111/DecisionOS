"""Report repository (versioned, org-RLS)."""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Report


async def add(
    session: AsyncSession,
    *,
    run_id: uuid.UUID,
    org_id: uuid.UUID,
    content: dict[str, Any],
    version: int = 1,
) -> Report:
    report = Report(run_id=run_id, org_id=org_id, content=content, version=version)
    session.add(report)
    await session.flush()
    return report


async def latest_for_run(session: AsyncSession, run_id: uuid.UUID) -> Report | None:
    result = await session.execute(
        select(Report).where(Report.run_id == run_id).order_by(Report.version.desc()).limit(1)
    )
    return result.scalar_one_or_none()


async def get(session: AsyncSession, report_id: uuid.UUID) -> Report | None:
    return await session.get(Report, report_id)
