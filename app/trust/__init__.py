"""Trust Layer: the deterministic confidence-band rubric (High/Medium/Low/
Insufficient) and trust signals (ADR-0010, docs-v2/06-trust-and-explainability.md).
The band is computed here from evidence coverage — never chosen by a model (M2).
"""

from __future__ import annotations

from app.trust.rubric import (
    CONFLICT,
    FACT,
    INFERENCE,
    UNKNOWN,
    classify_evidence,
    compute_band,
    source_quality,
    tier_weight,
)

__all__ = [
    "CONFLICT",
    "FACT",
    "INFERENCE",
    "UNKNOWN",
    "classify_evidence",
    "compute_band",
    "source_quality",
    "tier_weight",
]
