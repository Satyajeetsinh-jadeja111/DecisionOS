"""Report-share repository — org-RLS for management; a token-scoped RLS policy
(migration 0003) lets an unauthenticated reader resolve exactly one shared report.

Only the SHA-256 hash of the share token is stored; the raw token is shown to the
creator once and never persisted.
"""

from __future__ import annotations

import datetime as dt
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Report, ReportShare


async def create(
    session: AsyncSession,
    *,
    report_id: uuid.UUID,
    org_id: uuid.UUID,
    token_hash: str,
    expires_at: dt.datetime | None,
) -> ReportShare:
    share = ReportShare(
        report_id=report_id, org_id=org_id, token_hash=token_hash, expires_at=expires_at
    )
    session.add(share)
    await session.flush()
    return share


async def get(session: AsyncSession, share_id: uuid.UUID) -> ReportShare | None:
    return await session.get(ReportShare, share_id)


async def revoke(session: AsyncSession, share: ReportShare, *, when: dt.datetime) -> ReportShare:
    share.revoked_at = when
    await session.flush()
    return share


async def resolve_active(
    session: AsyncSession, token_hash: str, *, now: dt.datetime
) -> tuple[ReportShare, Report] | None:
    """Resolve a non-revoked, non-expired share + its report by token hash.

    Runs under a session whose ``app.share_token`` GUC equals ``token_hash`` so the
    token-scoped RLS policy exposes exactly this share/report and nothing else.
    """
    result = await session.execute(
        select(ReportShare, Report)
        .join(Report, Report.id == ReportShare.report_id)
        .where(ReportShare.token_hash == token_hash, ReportShare.revoked_at.is_(None))
    )
    row = result.first()
    if row is None:
        return None
    share, report = row
    if share.expires_at is not None and share.expires_at <= now:
        return None
    return share, report
