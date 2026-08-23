"""Report-run repository + state-machine transitions (ADR-0014).

``report_run.status`` is the durable source of truth. ``advance`` enforces the
legal transition table (``RUN_TRANSITIONS``); illegal transitions raise
``InvalidTransitionError`` (409) so a run can never skip or reverse stages.
"""

from __future__ import annotations

import uuid
from decimal import Decimal
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import RUN_TRANSITIONS
from app.core.errors import InvalidTransitionError
from app.core.security import now_utc
from app.models import ReportRun


async def create(session: AsyncSession, *, decision_id: uuid.UUID, org_id: uuid.UUID) -> ReportRun:
    run = ReportRun(decision_id=decision_id, org_id=org_id, status="queued")
    session.add(run)
    await session.flush()
    return run


async def get(session: AsyncSession, run_id: uuid.UUID) -> ReportRun | None:
    return await session.get(ReportRun, run_id)


async def list_for_decision(session: AsyncSession, decision_id: uuid.UUID) -> list[ReportRun]:
    result = await session.execute(
        select(ReportRun)
        .where(ReportRun.decision_id == decision_id)
        .order_by(ReportRun.created_at.desc())
    )
    return list(result.scalars().all())


async def total_tokens_for_org(session: AsyncSession, org_id: uuid.UUID) -> int:
    """Cumulative tokens across the org's runs (for tenant-budget admission control).

    RLS already scopes to the active org; the explicit predicate keeps intent clear.
    """
    result = await session.execute(
        select(func.coalesce(func.sum(ReportRun.tokens), 0)).where(ReportRun.org_id == org_id)
    )
    return int(result.scalar_one() or 0)


def can_transition(current: str, target: str) -> bool:
    return target in RUN_TRANSITIONS.get(current, frozenset())


async def advance(
    session: AsyncSession,
    run: ReportRun,
    target: str,
    *,
    stage: str | None = None,
    checkpoint: dict[str, Any] | None = None,
) -> ReportRun:
    """Move ``run`` to ``target`` if the transition is legal, else raise (409)."""
    if not can_transition(run.status, target):
        raise InvalidTransitionError(f"illegal run transition {run.status!r} -> {target!r}")
    run.status = target
    if stage is not None:
        run.stage = stage
    if checkpoint is not None:
        # Merge so earlier checkpoint keys survive across stages.
        merged = dict(run.checkpoint or {})
        merged.update(checkpoint)
        run.checkpoint = merged
    await session.flush()
    return run


async def finalize(
    session: AsyncSession,
    run: ReportRun,
    *,
    verdict: str,
    coverage: dict[str, Any],
    trust_signals: dict[str, Any] | None,
    confidence_band: str | None = None,
    tokens: int,
    cost_usd: Decimal,
) -> ReportRun:
    """Terminal transition reporting -> complete, recording the result + accounting."""
    await advance(session, run, "complete")
    run.verdict = verdict
    run.coverage = coverage
    run.trust_signals = trust_signals
    run.confidence_band = confidence_band
    run.tokens = tokens
    run.cost_usd = cost_usd
    run.finished_at = now_utc()
    await session.flush()
    return run


async def mark_failed(session: AsyncSession, run: ReportRun, reason: str) -> ReportRun:
    if run.status not in ("complete", "cancelled"):
        run.status = "failed"
        run.checkpoint = {**(run.checkpoint or {}), "error": reason}
        run.finished_at = now_utc()
        await session.flush()
    return run


async def mark_cancelled(session: AsyncSession, run: ReportRun) -> ReportRun:
    """Request cancellation (cooperative; the worker stops at the next stage)."""
    if run.status in ("complete", "failed", "cancelled"):
        return run
    run.status = "cancelled"
    run.finished_at = now_utc()
    await session.flush()
    return run
