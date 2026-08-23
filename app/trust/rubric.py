"""Deterministic Trust rubric (M2) — [06], ADR-0010.

The confidence **band** is computed here by a code-owned rubric from evidence
coverage, source-tier quality, corroboration, and contradictions — never chosen by a
model. Also provides the epistemic classification of evidence/claims:
FACT / INFERENCE / UNKNOWN / CONFLICT.
"""

from __future__ import annotations

from statistics import fmean
from typing import Any

# Epistemic labels for evidence and claims.
FACT = "fact"
INFERENCE = "inference"
UNKNOWN = "unknown"
CONFLICT = "conflict"

_TIER_WEIGHT = {"T1": 1.0, "T2": 0.75, "T3": 0.5, "T4": 0.25}


def tier_weight(tier: str | None) -> float:
    return _TIER_WEIGHT.get(tier or "", 0.4)


def classify_evidence(tier: str | None, certainty: str | None) -> str:
    """FACT for authoritative, high-certainty evidence; INFERENCE otherwise."""
    if tier in ("T1", "T2") and (certainty in ("high", "medium") or certainty is None):
        return FACT if tier == "T1" or certainty == "high" else INFERENCE
    return INFERENCE


def source_quality(tiers: list[str | None]) -> float:
    """Mean source-tier weight in [0,1] (0 when there are no sources)."""
    if not tiers:
        return 0.0
    return round(fmean(tier_weight(t) for t in tiers), 3)


def compute_band(
    coverage: dict[str, Any],
    tiers: list[str | None],
    conflicts: int,
    against_critical: bool,
) -> tuple[str, dict[str, Any]]:
    """Return (confidence_band, trust_signals).

    Bands: high / medium / low / insufficient. Any uncovered critical item forces
    ``insufficient`` — the rubric never asserts confidence the evidence can't support.
    """
    total = coverage.get("critical_total") or 0
    met = coverage.get("critical_met") or 0
    completeness = round(met / total, 3) if total else 0.0
    quality = source_quality(tiers)
    has_authoritative = "T1" in tiers
    complete = bool(coverage.get("complete"))

    if not complete:
        band = "insufficient"
    elif (
        completeness >= 1.0
        and conflicts == 0
        and has_authoritative
        and not against_critical
        and quality >= 0.6
    ):
        band = "high"
    elif completeness >= 0.8 and conflicts <= 1 and quality >= 0.4:
        band = "medium"
    else:
        band = "low"

    signals: dict[str, Any] = {
        "completeness": completeness,
        "source_quality": quality,
        "has_authoritative_source": has_authoritative,
        "corroboration": "single-source",  # one connector per item in the MVP
        "conflicts": conflicts,
        "band_rubric": band,
    }
    return band, signals
