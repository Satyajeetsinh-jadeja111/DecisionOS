"""Run executor: the DB-backed state machine that drives a run through the four
roles (ADR-0014). Called by the worker (from the Redis queue) and directly by
integration/E2E tests.

Design guarantees:
- **Crash-safe / resumable:** each stage persists its outputs *and* advances
  ``report_run.status`` in a single transaction, so a stage is atomic — a crash
  rolls back both and the stage re-runs cleanly. Resume = skip stages already
  reflected in the status.
- **Tenant-scoped:** every DB touch runs inside ``tenant_session(org_id)`` with the
  org from trusted job data — RLS applies exactly as in the API.
- **No network inside a transaction:** connector / LLM calls happen outside the DB
  transaction; only the resulting rows are written transactionally.
- **Cooperative cancellation:** the status is re-checked between stages.
- **Accounting + budget:** token usage is summed on the run as stages run; a run
  that would exceed its token budget fails instead of silently overspending.
"""

from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any

from app.core.config import get_settings
from app.core.enums import RUN_TERMINAL
from app.cost import BudgetExceededError, estimate_cost_usd
from app.domain import get_domain
from app.explain import EvidenceItem, ExplainContext, generate_explanation
from app.llm_gateway import LLMRequest, ModelTier, get_gateway
from app.pipeline import planner, reasoning, report, research
from app.pipeline.schemas import VerdictOut
from app.store.queue import publish_event
from app.store.repositories import claims as claims_repo
from app.store.repositories import decisions as decisions_repo
from app.store.repositories import evidence as evidence_repo
from app.store.repositories import reports as reports_repo
from app.store.repositories import run_events as events_repo
from app.store.repositories import runs as runs_repo
from app.store.repositories import sources as sources_repo
from app.store.session import tenant_session
from app.trust import compute_band

logger = logging.getLogger("app.pipeline")


@dataclass
class _Ctx:
    run_id: uuid.UUID
    org_id: uuid.UUID
    decision_id: uuid.UUID
    domain_key: str
    subject: dict[str, Any]
    title: str
    critical_items: set[str] = field(default_factory=set)
    verdicts: tuple[str, ...] = ()
    question: str = ""


async def _publish(run_id: uuid.UUID, event: str, data: dict[str, Any]) -> None:
    try:
        await publish_event(run_id, {"event": event, "data": data})
    except Exception:  # transport is best-effort; SSE also replays from the DB
        logger.debug("event publish failed", exc_info=True)


async def _check_budget(total_tokens: int) -> None:
    limit = get_settings().run_max_tokens
    if total_tokens > limit:
        raise BudgetExceededError(f"run exceeded token budget ({total_tokens} > {limit})")


async def execute_run(run_id: uuid.UUID, org_id: uuid.UUID) -> str:
    """Drive a run to a terminal state. Returns the final status."""
    ctx = await _load_context(run_id, org_id)
    if ctx is None:
        # Nothing to do (already terminal — e.g. cancelled/complete — or missing).
        return await _current_status(run_id, org_id)

    steps = (
        ("queued", _do_planning),
        ("planning", _do_research),
        ("researching", _do_reasoning),
        ("reasoning", _do_reporting),
        ("reporting", _do_complete),
    )
    try:
        for source_status, step in steps:
            current = await _current_status(run_id, org_id)
            if current == "cancelled":
                await _publish(run_id, "cancelled", {"run_id": str(run_id)})
                return "cancelled"
            if current in RUN_TERMINAL:
                return current
            if current != source_status:
                continue  # already past this stage (resume)
            await step(ctx)
    except BudgetExceededError as exc:
        await _fail(run_id, org_id, f"budget_exceeded: {exc}")
        return "failed"
    except Exception as exc:  # any stage failure → terminal failed (durable)
        logger.exception("run %s failed", run_id)
        await _fail(run_id, org_id, f"{type(exc).__name__}: {exc}")
        return "failed"
    return await _current_status(run_id, org_id)


# --------------------------------------------------------------------------- helpers


async def _load_context(run_id: uuid.UUID, org_id: uuid.UUID) -> _Ctx | None:
    async with tenant_session(org_id=org_id) as s:
        run = await runs_repo.get(s, run_id)
        if run is None or run.status in RUN_TERMINAL:
            return None
        decision = await decisions_repo.get(s, run.decision_id)
        if decision is None:
            return None
        domain = get_domain(decision.domain_key)
        return _Ctx(
            run_id=run_id,
            org_id=org_id,
            decision_id=decision.id,
            domain_key=decision.domain_key,
            subject=dict(decision.subject or {}),
            title=decision.title,
            critical_items={i.key for i in domain.checklist if i.critical},
            verdicts=domain.verdicts,
            question=domain.question,
        )


async def _current_status(run_id: uuid.UUID, org_id: uuid.UUID) -> str:
    async with tenant_session(org_id=org_id) as s:
        run = await runs_repo.get(s, run_id)
        return run.status if run else "failed"


async def _fail(run_id: uuid.UUID, org_id: uuid.UUID, reason: str) -> None:
    async with tenant_session(org_id=org_id) as s:
        run = await runs_repo.get(s, run_id)
        if run is not None:
            await runs_repo.mark_failed(s, run, reason)
            await events_repo.append(
                s,
                run_id=run_id,
                org_id=org_id,
                stage="failed",
                level="error",
                payload={"reason": reason},
            )
    await _publish(run_id, "failed", {"reason": reason})


# ------------------------------------------------------------------------- stages


async def _do_planning(ctx: _Ctx) -> None:
    domain = get_domain(ctx.domain_key)
    plan = planner.build_plan(domain)
    async with tenant_session(org_id=ctx.org_id) as s:
        run = await runs_repo.get(s, ctx.run_id)
        if run is None or run.status != "queued":
            return
        await runs_repo.advance(s, run, "planning", stage="planning", checkpoint={"plan": plan})
        await events_repo.append(
            s,
            run_id=ctx.run_id,
            org_id=ctx.org_id,
            stage="planning",
            payload={"connectors": plan["connectors"]},
        )
    await _publish(ctx.run_id, "stage", {"stage": "planning", "progress": 0.2})


async def _do_research(ctx: _Ctx) -> None:
    results = await research.gather(ctx.domain_key, ctx.subject)  # outside txn
    async with tenant_session(org_id=ctx.org_id) as s:
        run = await runs_repo.get(s, ctx.run_id)
        if run is None or run.status != "planning":
            return
        persisted = 0
        for result in results:
            if result.unavailable:
                await events_repo.append(
                    s,
                    run_id=ctx.run_id,
                    org_id=ctx.org_id,
                    stage="researching",
                    level="warn",
                    payload={"source": result.source.key, "unavailable": True},
                )
                continue
            source = await sources_repo.get_by_key(s, result.source.key)
            source_id = source.id if source else None
            for finding in result.findings:
                await evidence_repo.add(
                    s,
                    run_id=ctx.run_id,
                    org_id=ctx.org_id,
                    source_id=source_id,
                    statement=finding.statement,
                    # Persist the checklist item alongside the value so the Reasoning
                    # role can group evidence back to checklist items (evidence has no
                    # dedicated column; the frozen model is unchanged).
                    value={**finding.value, "_checklist_item": finding.checklist_item},
                    source_tier=result.source.tier,
                    freshness=finding.freshness,
                    observed_at=finding.observed_at,
                    extraction_certainty=finding.extraction_certainty,
                    license=result.source.license,
                    subject_ref=ctx.subject,
                )
                persisted += 1
        await runs_repo.advance(
            s, run, "researching", stage="researching", checkpoint={"evidence_count": persisted}
        )
        await events_repo.append(
            s,
            run_id=ctx.run_id,
            org_id=ctx.org_id,
            stage="researching",
            payload={"evidence_count": persisted},
        )
    await _publish(ctx.run_id, "stage", {"stage": "researching", "progress": 0.5})


async def _do_reasoning(ctx: _Ctx) -> None:
    # 1. Read evidence (short txn).
    async with tenant_session(org_id=ctx.org_id) as s:
        rows = await evidence_repo.list_for_run(s, ctx.run_id)
        views = [
            reasoning.EvidenceView(
                id=e.id,
                checklist_item=_evidence_item(e),
                statement=e.statement,
                value=dict(e.value or {}),
            )
            for e in rows
        ]
    specs = reasoning.build_claim_specs(views)
    coverage = reasoning.compute_coverage(ctx.critical_items, views)
    conflicts = sum(1 for spec in specs if spec.stance == "against")
    against_critical = any(
        spec.stance == "against" and spec.checklist_item in ctx.critical_items for spec in specs
    )
    # Deterministic confidence band (M2, ADR-0010) — computed by the Trust rubric,
    # never by the model.
    band, signals = compute_band(
        coverage, [r.source_tier for r in rows], conflicts, against_critical
    )

    # 2. Candidate verdict via the gateway (outside txn), only if coverage complete.
    verdict_tokens = 0
    verdict_cost = Decimal("0.0000")
    if coverage["complete"]:
        gateway = get_gateway()
        prompt = reasoning.build_verdict_prompt(
            ctx.subject, specs, coverage, verdicts=ctx.verdicts, question=ctx.question
        )
        resp = await gateway.complete(
            LLMRequest(
                tier=ModelTier.STRONG, prompt=prompt, run_id=str(ctx.run_id), purpose="verdict"
            ),
            response_model=VerdictOut,
        )
        model_verdict = str((resp.data or {}).get("verdict", ""))
        rationale = str((resp.data or {}).get("rationale", ""))
        verdict_tokens = resp.usage.total_tokens
        verdict_cost = estimate_cost_usd(
            resp.usage.model, resp.usage.input_tokens, resp.usage.output_tokens
        )
    else:
        model_verdict = "insufficient_evidence"
        rationale = "Insufficient evidence: one or more critical items are uncovered."
    verdict = reasoning.choose_verdict(
        coverage, specs, model_verdict, ctx.critical_items, verdicts=ctx.verdicts
    )

    # 3. Persist claims + links + checkpoint, advance status (atomic).
    async with tenant_session(org_id=ctx.org_id) as s:
        run = await runs_repo.get(s, ctx.run_id)
        if run is None or run.status != "researching":
            return
        for spec in specs:
            claim = await claims_repo.add_claim(
                s,
                run_id=ctx.run_id,
                org_id=ctx.org_id,
                statement=spec.statement,
                checklist_item=spec.checklist_item,
                stance=spec.stance,
            )
            for ev_id in spec.evidence_ids:
                await claims_repo.link_evidence(
                    s,
                    claim_id=claim.id,
                    evidence_id=ev_id,
                    org_id=ctx.org_id,
                    relation=spec.relation,
                )
        await _add_usage(run, verdict_tokens, verdict_cost)
        await _check_budget(run.tokens or 0)
        await runs_repo.advance(
            s,
            run,
            "reasoning",
            stage="reasoning",
            checkpoint={
                "coverage": coverage,
                "trust_signals": signals,
                "verdict_candidate": verdict,
                "verdict_rationale": rationale,
                "confidence_band": band,
            },
        )
        await events_repo.append(
            s,
            run_id=ctx.run_id,
            org_id=ctx.org_id,
            stage="reasoning",
            payload={"verdict_candidate": verdict, "coverage": coverage},
        )
    await _publish(ctx.run_id, "stage", {"stage": "reasoning", "progress": 0.75})


async def _do_reporting(ctx: _Ctx) -> None:
    # 1. Read claims + evidence + checkpoint (short txn).
    async with tenant_session(org_id=ctx.org_id) as s:
        run = await runs_repo.get(s, ctx.run_id)
        if run is None:
            return
        checkpoint = dict(run.checkpoint or {})
        claim_rows = await claims_repo.list_for_run(s, ctx.run_id)
        claims_payload: list[dict[str, Any]] = []
        for c in claim_rows:
            evs = await claims_repo.evidence_for_claim(s, c.id)
            claims_payload.append(
                {
                    "statement": c.statement,
                    "checklist_item": c.checklist_item,
                    "stance": c.stance or "for",
                    "evidence": [
                        {
                            "id": str(e.id),
                            "statement": e.statement,
                            "source_tier": e.source_tier,
                            "license": e.license,
                            "freshness": e.freshness,
                            "extraction_certainty": e.extraction_certainty,
                        }
                        for e in evs
                    ],
                }
            )
    coverage = checkpoint.get("coverage", {"missing_items": []})
    verdict = str(checkpoint.get("verdict_candidate", "insufficient_evidence"))

    # 2. Executive summary via the gateway (outside txn).
    gateway = get_gateway()
    subject_label = str(ctx.subject.get("address") or ctx.subject.get("location") or ctx.title)
    summary_prompt = (
        f"Write a 2-sentence executive summary for a decision on {subject_label} "
        f"({ctx.question or 'the decision'}). Verdict: {verdict}."
    )
    resp = await gateway.complete(
        LLMRequest(
            tier=ModelTier.FAST, prompt=summary_prompt, run_id=str(ctx.run_id), purpose="report"
        )
    )
    exec_summary = resp.text
    summary_tokens = resp.usage.total_tokens
    summary_cost = estimate_cost_usd(
        resp.usage.model, resp.usage.input_tokens, resp.usage.output_tokens
    )

    # 2b. Schema-validated, citation-checked explanation (M2.2). The verdict/band are
    # already fixed by the Trust engine; the model only explains. Invalid/hallucinated-
    # citation output is repaired once, then falls back to a deterministic explanation.
    band = str(checkpoint.get("confidence_band", "insufficient"))
    explain_ctx = ExplainContext(
        subject_label=str(ctx.subject.get("address", ctx.title)),
        verdict=verdict,
        confidence_band=band,
        coverage_missing=list(coverage.get("missing_items", [])),
        evidence=[
            EvidenceItem(
                id=ev["id"],
                statement=ev["statement"],
                checklist_item=c.get("checklist_item"),
                source_tier=ev.get("source_tier"),
                stance=c.get("stance", "for"),
            )
            for c in claims_payload
            for ev in c["evidence"]
        ],
    )
    explain = await generate_explanation(gateway, explain_ctx)
    explain_cost = estimate_cost_usd(explain.model, explain.input_tokens, explain.output_tokens)

    content = report.build_content(
        subject=ctx.subject,
        title=ctx.title,
        verdict=verdict,
        rationale=str(checkpoint.get("verdict_rationale", "")),
        executive_summary=exec_summary,
        coverage=coverage,
        claims=claims_payload,
        explanation=explain.explanation.model_dump(),
        explanation_source=explain.source,
    )

    # 3. Persist report + advance (atomic).
    async with tenant_session(org_id=ctx.org_id) as s:
        run = await runs_repo.get(s, ctx.run_id)
        if run is None or run.status != "reasoning":
            return
        await reports_repo.add(s, run_id=ctx.run_id, org_id=ctx.org_id, content=content, version=1)
        await _add_usage(run, summary_tokens, summary_cost)
        await _add_usage(run, explain.total_tokens, explain_cost)
        await _check_budget(run.tokens or 0)
        await runs_repo.advance(s, run, "reporting", stage="reporting")
        await events_repo.append(
            s, run_id=ctx.run_id, org_id=ctx.org_id, stage="reporting", payload={"report": "ready"}
        )
    await _publish(ctx.run_id, "stage", {"stage": "reporting", "progress": 0.9})


async def _do_complete(ctx: _Ctx) -> None:
    async with tenant_session(org_id=ctx.org_id) as s:
        run = await runs_repo.get(s, ctx.run_id)
        if run is None or run.status != "reporting":
            return
        checkpoint = dict(run.checkpoint or {})
        report_row = await reports_repo.latest_for_run(s, ctx.run_id)
        verdict = str(checkpoint.get("verdict_candidate", "insufficient_evidence"))
        coverage = checkpoint.get("coverage", {})
        signals = checkpoint.get("trust_signals")
        band = checkpoint.get("confidence_band")
        await runs_repo.finalize(
            s,
            run,
            verdict=verdict,
            coverage=coverage,
            trust_signals=signals,
            confidence_band=band if isinstance(band, str) else None,
            tokens=run.tokens or 0,
            cost_usd=run.cost_usd or Decimal("0.0000"),
        )
        await events_repo.append(
            s,
            run_id=ctx.run_id,
            org_id=ctx.org_id,
            stage="complete",
            payload={
                "verdict": verdict,
                "report_id": str(report_row.id) if report_row else None,
            },
        )
        report_id = str(report_row.id) if report_row else None
    await _publish(ctx.run_id, "complete", {"verdict": verdict, "report_id": report_id})


# --------------------------------------------------------------------------- misc


def _evidence_item(evidence: Any) -> str | None:
    """The checklist item a piece of evidence belongs to (from its value payload)."""
    value = evidence.value or {}
    return value.get("_checklist_item") or _infer_item_from_value(value)


def _infer_item_from_value(value: dict[str, Any]) -> str | None:
    # Stub connectors carry semantic keys we can map back to a checklist item.
    if "flood_risk" in value:
        return "hazard_flood"
    if "liens" in value:
        return "encumbrances_liens"
    if "zoning" in value:
        return "zoning_legal_use"
    if "tenure" in value:
        return "ownership_title"
    if "estimate_usd" in value:
        return "valuation"
    if "demand" in value:
        return "local_context"
    return None


async def _add_usage(run: Any, tokens: int, cost: Decimal) -> None:
    run.tokens = (run.tokens or 0) + tokens
    run.cost_usd = (run.cost_usd or Decimal("0.0000")) + cost
