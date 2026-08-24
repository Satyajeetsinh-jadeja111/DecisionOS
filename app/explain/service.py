"""Explainability service (M2.2): a schema-validated, citation-checked LLM explanation
with a repair-once-then-deterministic-fallback contract.

Authority boundary: the verdict and confidence band are decided deterministically by the
Trust engine and passed in fixed. The model only *authors the explanation*. Every
citation is validated against the supplied evidence ids; an explanation that cites an
unknown id (a hallucinated citation) is rejected. On any failure we repair exactly once
and, if still invalid, fall back to a deterministic explanation built from the evidence —
we never accept invalid model output, and we never block the run on the model.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from app.explain.builder import ExplainContext, build_messages
from app.explain.schemas import Citation, ReportExplanation, invalid_citations
from app.llm_gateway import Gateway, LLMRequest, ModelTier, OutputValidationError

logger = logging.getLogger("app.explain")


@dataclass
class ExplainResult:
    explanation: ReportExplanation
    source: str  # "llm" (validated model output) | "deterministic" (fallback)
    input_tokens: int = 0
    output_tokens: int = 0
    model: str = ""
    detail: str = ""  # why we fell back, when source == "deterministic"

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


async def generate_explanation(gateway: Gateway, ctx: ExplainContext) -> ExplainResult:
    """Produce a validated explanation, or a deterministic fallback. Never raises."""
    allowed = ctx.evidence_ids
    input_tokens = 0
    output_tokens = 0
    model = ""
    repair_note: str | None = None
    last_detail = "no_attempt"

    for attempt in (1, 2):  # original + one repair
        system, prompt = build_messages(ctx, repair_note=repair_note)
        try:
            resp = await gateway.complete(
                LLMRequest(
                    tier=ModelTier.STRONG,
                    prompt=prompt,
                    system=system,
                    purpose="explain",
                ),
                response_model=ReportExplanation,
            )
        except OutputValidationError:
            last_detail = "schema_invalid"
            repair_note = (
                "Your previous response was not valid JSON matching the required schema. "
                "Return ONLY the JSON object with the exact fields."
            )
            logger.info("explain: schema-invalid output (attempt %d)", attempt)
            continue

        input_tokens += resp.usage.input_tokens
        output_tokens += resp.usage.output_tokens
        model = resp.usage.model or model

        explanation = ReportExplanation.model_validate(resp.data or {})
        bad = invalid_citations(explanation, allowed)
        if not bad:
            return ExplainResult(
                explanation=explanation,
                source="llm",
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                model=model,
            )
        last_detail = f"invalid_citations:{','.join(bad)}"
        repair_note = (
            "These evidence ids do not exist and must NOT be cited: "
            f"{', '.join(bad)}. Cite only ids from the supplied evidence list, or move "
            "the point to `unknowns`."
        )
        logger.info("explain: rejected %d hallucinated citation(s)", len(bad))

    fallback = _deterministic_explanation(ctx)
    logger.info("explain: using deterministic fallback (%s)", last_detail)
    return ExplainResult(
        explanation=fallback,
        source="deterministic",
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        model=model,
        detail=last_detail,
    )


def _deterministic_explanation(ctx: ExplainContext) -> ReportExplanation:
    """A fully-cited explanation assembled from the evidence — no model involved.

    Used out-of-the-box (fake provider) and whenever the model output cannot be trusted.
    Every citation references a real evidence id, so this is always schema- and
    citation-valid.
    """
    supporting = [e for e in ctx.evidence if e.stance != "against"]
    against = [e for e in ctx.evidence if e.stance == "against"]

    key_findings = [Citation(statement=e.statement, evidence_ids=[e.id]) for e in supporting][:12]
    conflicts = [Citation(statement=e.statement, evidence_ids=[e.id]) for e in against][:12]

    n = len(ctx.evidence)
    summary = (
        f"Based on {n} piece(s) of retrieved evidence, the deterministic assessment for "
        f"{ctx.subject_label} is '{ctx.verdict}' at {ctx.confidence_band} confidence."
    )
    recommendations: list[str] = []
    if ctx.coverage_missing:
        recommendations.append("Obtain evidence for the uncovered critical items before deciding.")
    if against:
        recommendations.append("Investigate the conflicting findings noted above.")
    if not recommendations:
        recommendations.append("Proceed to professional inspection and legal review.")

    return ReportExplanation(
        executive_summary=summary,
        key_findings=key_findings,
        unknowns=list(ctx.coverage_missing),
        conflicts=conflicts,
        recommendations=recommendations,
    )


__all__ = ["ExplainContext", "ExplainResult", "generate_explanation"]
