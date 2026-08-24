"""Strict output schema for the LLM-authored explanation (M2.2).

Gemini *explains* the evidence; it never sets the verdict or the trust band (those are
deterministic). Every citation must reference an evidence id that was actually supplied
— unknown ids are rejected (see ``invalid_citations``), which triggers a repair pass and
then a deterministic fallback.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class Citation(BaseModel):
    statement: str
    evidence_ids: list[str] = Field(default_factory=list)


class ReportExplanation(BaseModel):
    executive_summary: str
    key_findings: list[Citation] = Field(default_factory=list)
    unknowns: list[str] = Field(default_factory=list)
    conflicts: list[Citation] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)


def invalid_citations(explanation: ReportExplanation, allowed: set[str]) -> list[str]:
    """Return any cited evidence id that is not in the supplied set (empty = clean)."""
    cited: list[str] = []
    for item in [*explanation.key_findings, *explanation.conflicts]:
        cited.extend(item.evidence_ids)
    return sorted({c for c in cited if c not in allowed})
