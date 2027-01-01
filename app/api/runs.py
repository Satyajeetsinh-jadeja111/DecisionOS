"""Runs, evidence, claims, report, sharing, outcome, and SSE endpoints ([11]).

Async run creation (202 + stream_url), idempotent via ``Idempotency-Key``; SSE
progress via a short-lived single-run ``stream_token`` (not PII); report sharing via
a hashed, revocable, optionally-expiring token; RBAC + tenant RLS throughout.
"""

from __future__ import annotations

import json
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable

import jwt
from fastapi import APIRouter, Depends, Header, Request
from fastapi.responses import StreamingResponse

from app.api.deps import Principal, get_principal, rate_limit_api, require_write
from app.core.config import get_settings
from app.core.enums import RUN_TERMINAL
from app.core.errors import UnauthorizedError
from app.core.security import create_stream_token, decode_stream_token
from app.schemas.run import (
    ClaimEvidenceRef,
    ClaimResponse,
    EvidenceResponse,
    OutcomeCreate,
    OutcomeResponse,
    ReportResponse,
    RunAccepted,
    RunCreate,
    RunResponse,
    ShareCreate,
    ShareResponse,
    StreamTokenResponse,
)
from app.services import run as run_service
from app.store.queue import event_channel
from app.store.redis import get_redis

router = APIRouter(tags=["runs"])


def _run_response(run: object, report_id: uuid.UUID | None) -> RunResponse:
    return RunResponse(
        run_id=run.id,  # type: ignore[attr-defined]
        decision_id=run.decision_id,  # type: ignore[attr-defined]
        status=run.status,  # type: ignore[attr-defined]
        stage=run.stage,  # type: ignore[attr-defined]
        verdict=run.verdict,  # type: ignore[attr-defined]
        confidence_band=run.confidence_band,  # type: ignore[attr-defined]
        trust_signals=run.trust_signals,  # type: ignore[attr-defined]
        coverage=run.coverage,  # type: ignore[attr-defined]
        tokens=run.tokens,  # type: ignore[attr-defined]
        cost_usd=run.cost_usd,  # type: ignore[attr-defined]
        report_id=report_id,
        created_at=run.created_at,  # type: ignore[attr-defined]
        finished_at=run.finished_at,  # type: ignore[attr-defined]
    )


@router.post("/decisions/{decision_id}/runs", status_code=202, response_model=RunAccepted)
async def create_run(
    decision_id: uuid.UUID,
    body: RunCreate | None = None,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    principal: Principal = Depends(require_write),
) -> RunAccepted:
    depth = (body or RunCreate()).depth
    created = await run_service.create_run(
        org_id=principal.org_id,
        actor_user_id=principal.user_id,
        decision_id=decision_id,
        depth=depth,
        idempotency_key=idempotency_key,
    )
    prefix = get_settings().api_v1_prefix
    return RunAccepted(
        run_id=created.run_id,
        status=created.status,
        stream_url=f"{prefix}/runs/{created.run_id}/events",
    )


@router.get("/decisions/{decision_id}/runs", response_model=list[RunResponse])
async def list_runs(
    decision_id: uuid.UUID, principal: Principal = Depends(rate_limit_api)
) -> list[RunResponse]:
    """Runs for a decision, newest first (powers the workspace run history)."""
    runs = await run_service.list_runs(org_id=principal.org_id, decision_id=decision_id)
    return [_run_response(r, None) for r in runs]


@router.get("/runs/{run_id}", response_model=RunResponse)
async def get_run(run_id: uuid.UUID, principal: Principal = Depends(rate_limit_api)) -> RunResponse:
    run, report_id = await run_service.get_run(org_id=principal.org_id, run_id=run_id)
    return _run_response(run, report_id)


@router.post("/runs/{run_id}/cancel", response_model=RunResponse)
async def cancel_run(
    run_id: uuid.UUID, principal: Principal = Depends(require_write)
) -> RunResponse:
    run = await run_service.cancel_run(
        org_id=principal.org_id, actor_user_id=principal.user_id, run_id=run_id
    )
    return _run_response(run, None)


@router.get("/runs/{run_id}/evidence", response_model=list[EvidenceResponse])
async def list_evidence(
    run_id: uuid.UUID, principal: Principal = Depends(rate_limit_api)
) -> list[EvidenceResponse]:
    rows = await run_service.list_evidence(org_id=principal.org_id, run_id=run_id)
    return [EvidenceResponse.model_validate(e) for e in rows]


@router.get("/runs/{run_id}/claims", response_model=list[ClaimResponse])
async def list_claims(
    run_id: uuid.UUID, principal: Principal = Depends(rate_limit_api)
) -> list[ClaimResponse]:
    rows = await run_service.list_claims(org_id=principal.org_id, run_id=run_id)
    return [
        ClaimResponse(
            id=claim.id,
            statement=claim.statement,
            checklist_item=claim.checklist_item,
            stance=claim.stance,
            evidence=[
                ClaimEvidenceRef(
                    id=ev.id,
                    statement=ev.statement,
                    source_tier=ev.source_tier,
                    license=ev.license,
                )
                for ev in evs
            ],
        )
        for claim, evs in rows
    ]


@router.get("/runs/{run_id}/report", response_model=ReportResponse)
async def get_report(
    run_id: uuid.UUID, principal: Principal = Depends(rate_limit_api)
) -> ReportResponse:
    report = await run_service.get_report(org_id=principal.org_id, run_id=run_id)
    return ReportResponse.model_validate(report)


@router.post("/runs/{run_id}/stream-token", response_model=StreamTokenResponse)
async def issue_stream_token(
    run_id: uuid.UUID, principal: Principal = Depends(rate_limit_api)
) -> StreamTokenResponse:
    # Confirm the run belongs to the caller's org before issuing a token.
    await run_service.get_run(org_id=principal.org_id, run_id=run_id)
    token = create_stream_token(run_id=run_id, org_id=principal.org_id)
    return StreamTokenResponse(
        stream_token=token, expires_in_seconds=get_settings().stream_token_ttl_seconds
    )


async def _stream_org(request: Request, run_id: uuid.UUID, stream_token: str | None) -> uuid.UUID:
    """Authorize an SSE connection via stream token (query) or bearer (header)."""
    if stream_token:
        try:
            claims = decode_stream_token(stream_token)
        except jwt.PyJWTError as exc:
            raise UnauthorizedError("invalid or expired stream token") from exc
        if str(claims.get("run")) != str(run_id):
            raise UnauthorizedError("stream token is not scoped to this run")
        return uuid.UUID(str(claims["org"]))
    principal = await get_principal(request)
    return principal.org_id


def _sse(event: str, data: dict[str, object]) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


@router.get("/runs/{run_id}/events")
async def stream_events(
    run_id: uuid.UUID, request: Request, stream_token: str | None = None
) -> StreamingResponse:
    org_id = await _stream_org(request, run_id, stream_token)
    # Authorize + fetch current state (raises 404 if the run isn't in this org).
    run, _report_id = await run_service.get_run(org_id=org_id, run_id=run_id)

    async def gen() -> AsyncIterator[str]:
        # 1. Replay persisted events (ordered) so late/reconnecting clients catch up.
        events = await run_service.list_events(org_id=org_id, run_id=run_id)
        for ev in events:
            yield _sse(ev.stage or "event", {"stage": ev.stage, "payload": ev.payload})
        # 2. If already terminal, emit a final marker and close.
        if run.status in RUN_TERMINAL:
            yield _sse(run.status, {"status": run.status, "verdict": run.verdict})
            return
        # 3. Otherwise subscribe for live progress until a terminal event / timeout.
        pubsub = get_redis().pubsub()
        await pubsub.subscribe(event_channel(run_id))
        try:
            ticks = 0
            while ticks < 120:  # ~120s safety cap
                message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
                if message is not None and message.get("type") == "message":
                    data = json.loads(message["data"])
                    yield _sse(str(data.get("event", "stage")), dict(data.get("data", {})))
                    if data.get("event") in ("complete", "failed", "cancelled"):
                        return
                    continue
                latest, _ = await run_service.get_run(org_id=org_id, run_id=run_id)
                if latest.status in RUN_TERMINAL:
                    yield _sse(latest.status, {"status": latest.status, "verdict": latest.verdict})
                    return
                ticks += 1
        finally:
            await pubsub.unsubscribe(event_channel(run_id))
            close_pubsub: Callable[[], Awaitable[None]] = pubsub.aclose
            await close_pubsub()

    return StreamingResponse(gen(), media_type="text/event-stream")


@router.post("/runs/{run_id}/report/share", status_code=201, response_model=ShareResponse)
async def create_share(
    run_id: uuid.UUID,
    body: ShareCreate | None = None,
    principal: Principal = Depends(require_write),
) -> ShareResponse:
    share, raw_token = await run_service.create_share(
        org_id=principal.org_id,
        actor_user_id=principal.user_id,
        run_id=run_id,
        expires_in_seconds=(body or ShareCreate()).expires_in_seconds,
    )
    return ShareResponse(
        share_id=share.id,
        share_token=raw_token,
        share_url=f"{get_settings().api_v1_prefix}/r/{raw_token}",
        expires_at=share.expires_at,
    )


@router.delete("/report-shares/{share_id}", status_code=204)
async def revoke_share(share_id: uuid.UUID, principal: Principal = Depends(require_write)) -> None:
    await run_service.revoke_share(
        org_id=principal.org_id, actor_user_id=principal.user_id, share_id=share_id
    )


@router.get("/r/{share_token}")
async def public_shared_report(share_token: str) -> dict[str, object]:
    """Public, read-only access to a shared report (no authentication)."""
    report = await run_service.resolve_share(share_token)
    return {"report_id": str(report.id), "content": report.content}


@router.post("/runs/{run_id}/outcome", response_model=OutcomeResponse)
async def submit_outcome(
    run_id: uuid.UUID,
    body: OutcomeCreate,
    principal: Principal = Depends(require_write),
) -> OutcomeResponse:
    outcome = await run_service.submit_outcome(
        org_id=principal.org_id,
        actor_user_id=principal.user_id,
        run_id=run_id,
        followed=body.followed,
        result=body.result,
        would_repeat=body.would_repeat,
        notes=body.notes,
    )
    return OutcomeResponse.model_validate(outcome)


@router.get("/runs/{run_id}/outcome", response_model=OutcomeResponse)
async def get_outcome(
    run_id: uuid.UUID, principal: Principal = Depends(rate_limit_api)
) -> OutcomeResponse:
    outcome = await run_service.get_outcome(org_id=principal.org_id, run_id=run_id)
    return OutcomeResponse.model_validate(outcome)
