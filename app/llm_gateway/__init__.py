"""The single choke point for ALL model and tool access (ADR-0009).

Provider routing, output-schema validation, and (from later batches) minimal
safety + per-run budget enforcement + cost/token logging live here. Direct
provider-SDK imports elsewhere are lint-blocked (§15.5); only
``app.llm_gateway.providers.gemini`` may import ``google-genai`` (ADR-0016).
"""

from __future__ import annotations

from app.llm_gateway.gateway import (
    EmptyRequestError,
    Gateway,
    OutputValidationError,
    build_gateway,
    get_gateway,
    register_provider_factory,
)
from app.llm_gateway.schemas import LLMRequest, LLMResponse, LLMUsage, ModelTier

__all__ = [
    "EmptyRequestError",
    "Gateway",
    "LLMRequest",
    "LLMResponse",
    "LLMUsage",
    "ModelTier",
    "OutputValidationError",
    "build_gateway",
    "get_gateway",
    "register_provider_factory",
]
