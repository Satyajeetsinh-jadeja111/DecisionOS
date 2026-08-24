"""Explainability subsystem (M2.2).

Turns the deterministic verdict + supplied evidence into a schema-validated,
citation-checked, LLM-authored explanation — with a repair-once-then-deterministic
fallback so the run always gets a valid, fully-cited explanation. The Trust engine
remains authoritative over the verdict and confidence band; this layer only explains.
"""

from __future__ import annotations

from app.explain.builder import EvidenceItem, ExplainContext, build_messages
from app.explain.schemas import Citation, ReportExplanation, invalid_citations
from app.explain.service import ExplainResult, generate_explanation

__all__ = [
    "Citation",
    "EvidenceItem",
    "ExplainContext",
    "ExplainResult",
    "ReportExplanation",
    "build_messages",
    "generate_explanation",
    "invalid_citations",
]
