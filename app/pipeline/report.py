"""Report Generator role — [04 §4.2], [06] Explainability (basic in M1.2).

Assembles a deterministic, fully-attributed report from the reasoned claims +
evidence, following the domain's ``report_sections`` template. The LLM contributes
only a free-text executive summary (validated/sanitized via the gateway); every
factual section is built from persisted claims/evidence so nothing is asserted
without provenance. Rich LLM-authored explainability is M2.2.
"""

from __future__ import annotations

from typing import Any

from app.trust import CONFLICT, FACT, INFERENCE, UNKNOWN, classify_evidence


def build_content(
    *,
    subject: dict[str, Any],
    title: str,
    verdict: str,
    rationale: str,
    executive_summary: str,
    coverage: dict[str, Any],
    claims: list[dict[str, Any]],
    explanation: dict[str, Any] | None = None,
    explanation_source: str = "deterministic",
) -> dict[str, Any]:
    for_claims = [c for c in claims if c["stance"] == "for"]
    against_claims = [c for c in claims if c["stance"] == "against"]

    # Epistemic labelling (M2): each evidence item is a FACT (authoritative, certain)
    # or an INFERENCE; missing critical items are UNKNOWNs; against-claims are
    # CONFLICTs. Nothing is asserted beyond what the evidence supports.
    evidence_flat: list[dict[str, Any]] = []
    for c in claims:
        for ev in c["evidence"]:
            evidence_flat.append(
                {
                    **ev,
                    "checklist_item": c["checklist_item"],
                    "kind": classify_evidence(
                        ev.get("source_tier"), ev.get("extraction_certainty")
                    ),
                }
            )

    next_actions: list[str] = []
    for item in coverage.get("missing_items", []):
        next_actions.append(f"Obtain evidence for the uncovered critical item: {item}.")
    for c in against_claims:
        next_actions.append(f"Investigate risk in '{c['checklist_item']}': {c['statement']}")
    if not next_actions:
        next_actions.append(
            "Proceed to a professional inspection and legal review before purchase."
        )

    return {
        "subject": subject,
        "title": title,
        "recommendation": {"verdict": verdict, "rationale": rationale},
        "executive_summary": executive_summary,
        "why": [c["statement"] for c in for_claims],
        "why_not": [c["statement"] for c in against_claims],
        "evidence": evidence_flat,
        "conflicting_evidence": [
            {"checklist_item": c["checklist_item"], "statement": c["statement"]}
            for c in against_claims
        ],
        "assumptions": [
            "Findings are from single-source stub connectors (M1.2); "
            "corroboration across sources is added in M3.",
        ],
        "unknowns": coverage.get("missing_items", []),
        "risks": [c["statement"] for c in against_claims],
        "recommended_next_actions": next_actions,
        "coverage": coverage,
        # LLM-authored, citation-validated explanation (M2.2). ``explanation_source``
        # is honest: "llm" only when the model produced schema- and citation-valid
        # output; "deterministic" when we fell back (incl. the fake provider).
        "explanation": explanation,
        "explanation_source": explanation_source,
        # Epistemic breakdown for the Explainability UI.
        "epistemics": {
            FACT: sum(1 for e in evidence_flat if e["kind"] == FACT),
            INFERENCE: sum(1 for e in evidence_flat if e["kind"] == INFERENCE),
            CONFLICT: len(against_claims),
            UNKNOWN: len(coverage.get("missing_items", [])),
        },
    }
