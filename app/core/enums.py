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

# report_run.verdict ([11] Verdict enum) — nullable in DB. Each domain declares its
# own ordered verdict space with the convention: [0] = best/positive, [1] = caution,
# and the last element is always the "insufficient_evidence" sentinel.
VERDICTS: tuple[str, ...] = ("buy", "buy_with_caution", "do_not_buy", "insufficient_evidence")

# Business-location domain verdict space (same shape/convention as VERDICTS).
BUSINESS_VERDICTS: tuple[str, ...] = (
    "go",
    "go_with_caution",
    "not_advised",
    "insufficient_evidence",
)

# Union of every domain's verdict space — the DB CHECK constraint allows any of these.
ALL_VERDICTS: tuple[str, ...] = tuple(dict.fromkeys(VERDICTS + BUSINESS_VERDICTS))

# report_run.confidence_band ([06], [11] ConfidenceBand) — nullable in DB.
CONFIDENCE_BANDS: tuple[str, ...] = ("high", "medium", "low", "insufficient")

# Ordered non-terminal pipeline stages (the run advances through these in order).
RUN_STAGES: tuple[str, ...] = ("planning", "researching", "reasoning", "reporting")

# Terminal run states (no outgoing transitions).
RUN_TERMINAL: frozenset[str] = frozenset({"complete", "failed", "cancelled"})

# Valid run-status transitions (ADR-0014 state machine). Any non-terminal state may
# also go to ``failed`` or ``cancelled``; the linear happy path is queued → … → complete.
RUN_TRANSITIONS: dict[str, frozenset[str]] = {
    "queued": frozenset({"planning", "failed", "cancelled"}),
    "planning": frozenset({"researching", "failed", "cancelled"}),
    "researching": frozenset({"reasoning", "failed", "cancelled"}),
    "reasoning": frozenset({"reporting", "failed", "cancelled"}),
    "reporting": frozenset({"complete", "failed", "cancelled"}),
    "complete": frozenset(),
    "failed": frozenset(),
    "cancelled": frozenset(),
}

# claim.stance ([05] §5.4)
CLAIM_STANCES: tuple[str, ...] = ("for", "against")

# claim_evidence.relation ([05] §5.4)
CLAIM_EVIDENCE_RELATIONS: tuple[str, ...] = ("supports", "contradicts")
