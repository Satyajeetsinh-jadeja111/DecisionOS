"""Enumerated value sets for the decision data model (used for CHECK constraints
and schema validation). Values are the documented ones from [11-api-spec] / [06].
"""

from __future__ import annotations

# decision.status ([11] Decision enum)
DECISION_STATUSES: tuple[str, ...] = ("draft", "ready", "running", "complete", "failed")

# report_run.status ([11] ReportRun enum)
RUN_STATUSES: tuple[str, ...] = (
    "queued",
    "planning",
    "researching",
    "reasoning",
    "reporting",
    "complete",
    "failed",
    "cancelled",
)

# report_run.verdict ([11] Verdict enum) — MVP property verdict space; nullable in DB.
VERDICTS: tuple[str, ...] = ("buy", "buy_with_caution", "do_not_buy", "insufficient_evidence")

# report_run.confidence_band ([06], [11] ConfidenceBand) — nullable in DB.
CONFIDENCE_BANDS: tuple[str, ...] = ("high", "medium", "low", "insufficient")

# claim.stance ([05] §5.4)
CLAIM_STANCES: tuple[str, ...] = ("for", "against")

# claim_evidence.relation ([05] §5.4)
CLAIM_EVIDENCE_RELATIONS: tuple[str, ...] = ("supports", "contradicts")
