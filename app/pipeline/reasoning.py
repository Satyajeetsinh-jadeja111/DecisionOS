"""Reasoning + Verification role — [04 §4.2], [06] Trust.

Deterministic parts (claims, coverage, safety gate) live here; the *candidate
verdict* comes from the LLM via the gateway (the runner makes that call and passes
the result to ``choose_verdict``). Key guarantees:

- Every claim is derived from actual evidence and links back to the evidence ids
  that produced it (provenance: verdict → claim → evidence → source).
- If any **critical** checklist item lacks evidence, the verdict is forced to
  ``insufficient_evidence`` — the model is never asked to fill the gap.
- The model's verdict is re-validated against the domain verdict space and cannot
  upgrade past a critical "against" claim (no unsupported optimism).
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Any

# The verdict space is passed in per-domain; "insufficient_evidence" is the shared
# sentinel every domain includes as the last element of its verdict tuple.
_INSUFFICIENT = "insufficient_evidence"


@dataclass
class EvidenceView:
    id: uuid.UUID
    checklist_item: str | None
    statement: str
    value: dict[str, Any]


@dataclass
class ClaimSpec:
    statement: str
    checklist_item: str
    stance: str  # "for" | "against"
    relation: str  # "supports" | "contradicts"
    evidence_ids: list[uuid.UUID] = field(default_factory=list)


def _is_risky(checklist_item: str, value: dict[str, Any]) -> bool:
    # Generic, domain-agnostic risk flag a connector can set on any finding.
    if value.get("_risk") is True:
        return True
    # Property-specific signals (kept for the property domain's stub connectors).
    if checklist_item == "hazard_flood" and value.get("flood_risk") == "high":
        return True
    return checklist_item == "encumbrances_liens" and int(value.get("liens", 0) or 0) > 0


def build_claim_specs(evidence: list[EvidenceView]) -> list[ClaimSpec]:
    """One claim per checklist item that has evidence; stance from risk signals."""
    grouped: dict[str, list[EvidenceView]] = {}
    for ev in evidence:
        if ev.checklist_item:
            grouped.setdefault(ev.checklist_item, []).append(ev)

    specs: list[ClaimSpec] = []
    for item, evs in grouped.items():
        risky = any(_is_risky(item, e.value) for e in evs)
        stance = "against" if risky else "for"
        relation = "contradicts" if risky else "supports"
        lead = evs[0].statement
        specs.append(
            ClaimSpec(
                statement=lead,
                checklist_item=item,
                stance=stance,
                relation=relation,
                evidence_ids=[e.id for e in evs],
            )
        )
    return specs


def compute_coverage(critical_items: set[str], evidence: list[EvidenceView]) -> dict[str, Any]:
    covered = {e.checklist_item for e in evidence if e.checklist_item}
    met = sorted(critical_items & covered)
    missing = sorted(critical_items - covered)
    return {
        "critical_total": len(critical_items),
        "critical_met": len(met),
        "met_items": met,
        "missing_items": missing,
        "complete": len(missing) == 0,
    }


def trust_signals(coverage: dict[str, Any], specs: list[ClaimSpec]) -> dict[str, Any]:
    total = coverage["critical_total"] or 1
    conflicts = sum(1 for s in specs if s.stance == "against")
    return {
        "completeness": round(coverage["critical_met"] / total, 2),
        "corroboration": "single-source",  # one connector per item in the MVP
        "conflicts": conflicts,
    }


def build_verdict_prompt(
    subject: dict[str, Any],
    specs: list[ClaimSpec],
    coverage: dict[str, Any],
    *,
    verdicts: tuple[str, ...],
    question: str,
) -> str:
    space = "|".join(verdicts)
    subject_label = subject.get("address") or subject.get("location") or "unknown"
    lines = [
        f"You are assessing {question}. Return JSON only:",
        f'{{"verdict": "<{space}>", "rationale": "<one sentence>"}}',
        f"Subject: {subject_label}",
        f"Critical coverage: {coverage['critical_met']}/{coverage['critical_total']}.",
        "Findings:",
    ]
    lines += [f"- [{s.stance}] {s.checklist_item}: {s.statement}" for s in specs]
    return "\n".join(lines)


def choose_verdict(
    coverage: dict[str, Any],
    specs: list[ClaimSpec],
    model_verdict: str,
    critical_items: set[str],
    *,
    verdicts: tuple[str, ...],
) -> str:
    """Reconcile the model's verdict with the deterministic safety gates.

    Convention (see DomainConfig.verdicts): ``verdicts[0]`` is the best/positive
    verdict and ``verdicts[1]`` is the caution verdict. A missing critical item forces
    ``insufficient_evidence``; an "against" claim on a critical item blocks the model
    from returning the top positive verdict (no unsupported optimism).
    """
    if not coverage["complete"]:
        return _INSUFFICIENT
    caution = verdicts[1] if len(verdicts) > 1 else verdicts[0]
    verdict = model_verdict if model_verdict in verdicts else caution
    against_critical = any(
        s.stance == "against" and s.checklist_item in critical_items for s in specs
    )
    if against_critical and verdict == verdicts[0]:
        verdict = caution
    return verdict
