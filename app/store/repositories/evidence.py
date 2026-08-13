"""Evidence repository (immutable; INSERT/SELECT only) — org-RLS."""

from __future__ import annotations

import datetime as dt
import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Evidence


async def add(
    session: AsyncSession,
    *,
    run_id: uuid.UUID,
    org_id: uuid.UUID,
    source_id: uuid.UUID | None,
    statement: str,
    value: dict[str, Any] | None = None,
    source_tier: str | None = None,
    freshness: str | None = None,
    observed_at: dt.datetime | None = None,
    extraction_certainty: str | None = None,
    license: str | None = None,
    subject_ref: dict[str, Any] | None = None,
    supersedes_id: uuid.UUID | None = None,
) -> Evidence:
    evidence = Evidence(
        run_id=run_id,
        org_id=org_id,
        source_id=source_id,
        statement=statement,
        value=value,
        source_tier=source_tier,
        freshness=freshness,
        observed_at=observed_at,
        extraction_certainty=extraction_certainty,
        license=license,
        subject_ref=subject_ref,
        supersedes_id=supersedes_id,
    )
    session.add(evidence)
    await session.flush()
    return evidence


async def list_for_run(session: AsyncSession, run_id: uuid.UUID) -> list[Evidence]:
    result = await session.execute(
        select(Evidence).where(Evidence.run_id == run_id).order_by(Evidence.created_at)
    )
    return list(result.scalars().all())
