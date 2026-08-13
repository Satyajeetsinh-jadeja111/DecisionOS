"""Structured-output contracts for LLM-backed pipeline stages.

Only the model's *candidate verdict* is a structured LLM output in M1.2 (validated
by the gateway against this schema, then re-checked against the domain verdict
space). Planner/Research are deterministic; the Reporter uses free-text summary.
"""

from __future__ import annotations

from pydantic import BaseModel


class VerdictOut(BaseModel):
    verdict: str
    rationale: str = ""
