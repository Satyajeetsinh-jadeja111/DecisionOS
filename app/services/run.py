"""Run service: idempotent run creation + lifecycle + evidence/claims/report/
outcome/share reads and mutations, all under the caller's tenant context (RLS).

The pipeline execution itself lives in ``app.pipeline.runner`` (invoked by the
worker off the Redis queue); this service is the API-facing boundary.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import secrets
import uuid
from dataclasses import dataclass

from app.billing import token_limit as plan_token_limit
from app.core.config import get_settings
from app.core.errors import ConflictError, NotFoundError, PaymentRequiredError
from app.core.security import hash_token, now_utc
from app.models import Claim, Evidence, Outcome, Report, ReportRun, ReportShare, RunEvent
from app.store.queue import enqueue_run
from app.store.repositories import audit
from app.store.repositories import claims as claims_repo
from app.store.repositories import decisions as decisions_repo
from app.store.repositories import evidence as evidence_repo
from app.store.repositories import idempotency as idempotency_repo
from app.store.repositories import orgs as orgs_repo
from app.store.repositories import outcomes as outcomes_repo
from app.store.repositories import reports as reports_repo
from app.store.repositories import run_events as events_repo
from app.store.repositories import runs as runs_repo
from app.store.repositories import shares as shares_repo
from app.store.session import share_session, tenant_session


@dataclass
class RunCreation:
    run_id: uuid.UUID
    status: str
    replayed: bool


def _request_hash(decision_id: uuid.UUID, depth: str) -> str:
    return hashlib.sha256(f"{decision_id}:{depth}".encode()).hexdigest()


async def create_run(
    *,
    org_id: uuid.UUID,
    actor_user_id: uuid.UUID,
    decision_id: uuid.UUID,
    depth: str = "deep",
    idempotency_key: str | None = None,
) -> RunCreation:
    request_hash = _request_hash(decision_id, depth)
    fresh = False
    async with tenant_session(org_id=org_id) as s:
        decision = await decisions_repo.get(s, decision_id)
        if decision is None or decision.deleted_at is not None:
            raise NotFoundError("decision not found")

        # Tenant-budget admission control (M3 cost + M4 plans): a fresh run is refused
        # (402) once the org's cumulative token budget is exhausted. The effective
        # limit is the tighter of the org's plan quota and the config fallback; an
        # unlimited plan uses only the config value. Replays are always allowed.
        org = await orgs_repo.get_org(s, org_id)
        _limits = [
            x
            for x in (
                plan_token_limit(org.plan if org else None),
                get_settings().tenant_run_token_budget,
            )
            if x is not None
        ]
        budget = min(_limits) if _limits else None
        used = await runs_repo.total_tokens_for_org(s, org_id)

        if idempotency_key is None:
            if budget is not None and used >= budget:
                raise PaymentRequiredError("organization token budget exhausted")
            run = await runs_repo.create(s, decision_id=decision_id, org_id=org_id)
            fresh = True
        else:
            row, won = await idempotency_repo.claim(
                s, org_id=org_id, key=idempotency_key, request_hash=request_hash
            )
            if not won:
                if row.request_hash != request_hash:
                    raise ConflictError("idempotency key reused with a different request")
                if row.run_id is None:
                    raise ConflictError("run creation already in progress for this key")
                existing = await runs_repo.get(s, row.run_id)
                if existing is None:
                    raise NotFoundError("run not found")
                return RunCreation(run_id=existing.id, status=existing.status, replayed=True)
            if budget is not None and used >= budget:
                raise PaymentRequiredError("organization token budget exhausted")
            run = await runs_repo.create(s, decision_id=decision_id, org_id=org_id)
            row.run_id = run.id
            await s.flush()
            fresh = True

        await audit.write_audit(
            s,
            org_id=org_id,
            actor_user_id=actor_user_id,
            action="run.create",
            entity_type="report_run",
            entity_id=run.id,
        )
        run_id, status = run.id, run.status

    if fresh:
        await enqueue_run(run_id, org_id)
    return RunCreation(run_id=run_id, status=status, replayed=not fresh)


def _ensure(run: ReportRun | None) -> ReportRun:
    if run is None:
        raise NotFoundError("run not found")
    return run


async def get_run(*, org_id: uuid.UUID, run_id: uuid.UUID) -> tuple[ReportRun, uuid.UUID | None]:
    async with tenant_session(org_id=org_id) as s:
        run = _ensure(await runs_repo.get(s, run_id))
        report = await reports_repo.latest_for_run(s, run_id)
        return run, (report.id if report else None)


async def list_runs(*, org_id: uuid.UUID, decision_id: uuid.UUID) -> list[ReportRun]:
    async with tenant_session(org_id=org_id) as s:
        decision = await decisions_repo.get(s, decision_id)
        if decision is None or decision.deleted_at is not None:
            raise NotFoundError("decision not found")
        return await runs_repo.list_for_decision(s, decision_id)


async def cancel_run(
    *, org_id: uuid.UUID, actor_user_id: uuid.UUID, run_id: uuid.UUID
) -> ReportRun:
    async with tenant_session(org_id=org_id) as s:
        run = _ensure(await runs_repo.get(s, run_id))
        run = await runs_repo.mark_cancelled(s, run)
        await events_repo.append(
            s,
            run_id=run_id,
            org_id=org_id,
            stage="cancelled",
            level="warn",
            payload={"by": str(actor_user_id)},
        )
        await audit.write_audit(
            s,
            org_id=org_id,
            actor_user_id=actor_user_id,
            action="run.cancel",
            entity_type="report_run",
            entity_id=run_id,
        )
        return run


async def list_evidence(*, org_id: uuid.UUID, run_id: uuid.UUID) -> list[Evidence]:
    async with tenant_session(org_id=org_id) as s:
        _ensure(await runs_repo.get(s, run_id))
        return await evidence_repo.list_for_run(s, run_id)


async def list_claims(
    *, org_id: uuid.UUID, run_id: uuid.UUID
) -> list[tuple[Claim, list[Evidence]]]:
    async with tenant_session(org_id=org_id) as s:
        _ensure(await runs_repo.get(s, run_id))
        claim_rows = await claims_repo.list_for_run(s, run_id)
        out: list[tuple[Claim, list[Evidence]]] = []
        for c in claim_rows:
            out.append((c, await claims_repo.evidence_for_claim(s, c.id)))
        return out


async def get_report(*, org_id: uuid.UUID, run_id: uuid.UUID) -> Report:
    async with tenant_session(org_id=org_id) as s:
        _ensure(await runs_repo.get(s, run_id))
        report = await reports_repo.latest_for_run(s, run_id)
        if report is None:
            raise NotFoundError("report not ready")
        return report


async def list_events(*, org_id: uuid.UUID, run_id: uuid.UUID) -> list[RunEvent]:
    async with tenant_session(org_id=org_id) as s:
        _ensure(await runs_repo.get(s, run_id))
        return await events_repo.list_for_run(s, run_id)


async def submit_outcome(
    *,
    org_id: uuid.UUID,
    actor_user_id: uuid.UUID,
    run_id: uuid.UUID,
    followed: bool | None,
    result: str | None,
    would_repeat: bool | None,
    notes: str | None,
) -> Outcome:
    async with tenant_session(org_id=org_id) as s:
        _ensure(await runs_repo.get(s, run_id))
        outcome = await outcomes_repo.upsert(
            s,
            run_id=run_id,
            org_id=org_id,
            followed=followed,
            result=result,
            would_repeat=would_repeat,
            notes=notes,
        )
        await audit.write_audit(
            s,
            org_id=org_id,
            actor_user_id=actor_user_id,
            action="outcome.submit",
            entity_type="outcome",
            entity_id=outcome.id,
        )
        return outcome


async def get_outcome(*, org_id: uuid.UUID, run_id: uuid.UUID) -> Outcome:
    async with tenant_session(org_id=org_id) as s:
        _ensure(await runs_repo.get(s, run_id))
        outcome = await outcomes_repo.get_for_run(s, run_id)
        if outcome is None:
            raise NotFoundError("no outcome recorded")
        return outcome


async def create_share(
    *,
    org_id: uuid.UUID,
    actor_user_id: uuid.UUID,
    run_id: uuid.UUID,
    expires_in_seconds: int | None,
) -> tuple[ReportShare, str]:
    raw_token = secrets.token_urlsafe(32)
    token_hash = hash_token(raw_token)
    expires_at: dt.datetime | None = None
    if expires_in_seconds is not None:
        expires_at = now_utc() + dt.timedelta(seconds=expires_in_seconds)
    async with tenant_session(org_id=org_id) as s:
        _ensure(await runs_repo.get(s, run_id))
        report = await reports_repo.latest_for_run(s, run_id)
        if report is None:
            raise NotFoundError("report not ready")
        share = await shares_repo.create(
            s, report_id=report.id, org_id=org_id, token_hash=token_hash, expires_at=expires_at
        )
        await audit.write_audit(
            s,
            org_id=org_id,
            actor_user_id=actor_user_id,
            action="report.share",
            entity_type="report_share",
            entity_id=share.id,
        )
        return share, raw_token


async def revoke_share(*, org_id: uuid.UUID, actor_user_id: uuid.UUID, share_id: uuid.UUID) -> None:
    async with tenant_session(org_id=org_id) as s:
        share = await shares_repo.get(s, share_id)
        if share is None:
            raise NotFoundError("share not found")
        await shares_repo.revoke(s, share, when=now_utc())
        await audit.write_audit(
            s,
            org_id=org_id,
            actor_user_id=actor_user_id,
            action="report.share.revoke",
            entity_type="report_share",
            entity_id=share_id,
        )


async def resolve_share(raw_token: str) -> Report:
    """Public, unauthenticated resolution of a shared report by raw token.

    Runs under a token-scoped session (no tenant context): the RLS share-token
    policy exposes exactly the matching, non-revoked, non-expired report.
    """
    token_hash = hash_token(raw_token)
    async with share_session(token_hash) as s:
        resolved = await shares_repo.resolve_active(s, token_hash, now=now_utc())
        if resolved is None:
            raise NotFoundError("shared report not found or no longer available")
        _share, report = resolved
        return report
