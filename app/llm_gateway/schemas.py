"""Typed LLM request/response contracts for the gateway.

Provider-agnostic: no provider or SDK types leak here. Callers select a model
*tier* (fast/strong); the gateway maps tiers to concrete provider models.
"""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel


class ModelTier(str, Enum):
    FAST = "fast"  # extraction / classification / summarization (Gemini Flash)
    STRONG = "strong"  # reasoning / verification / report (Gemini Pro)


class LLMRequest(BaseModel):
    tier: ModelTier
    prompt: str
    system: str | None = None
    max_output_tokens: int | None = None
    # Correlation / accounting (never trusted for tenant context).
    run_id: str | None = None
    purpose: str | None = None  # e.g. "planner", "extract", "reason", "report"


class LLMUsage(BaseModel):
    input_tokens: int = 0
    output_tokens: int = 0
    model: str = ""

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


class LLMResponse(BaseModel):
    text: str
    usage: LLMUsage
    # Parsed + schema-validated JSON when a response_model was requested.
    data: dict[str, Any] | None = None
