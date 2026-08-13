"""Provider protocol. Concrete adapters (fake, gemini) implement ``complete``.

A provider returns raw model text + token usage; the gateway is responsible for
JSON parsing + schema validation, budgets, safety, and routing.
"""

from __future__ import annotations

from typing import Protocol

from app.llm_gateway.schemas import LLMRequest, LLMResponse


class LLMProvider(Protocol):
    name: str

    async def complete(self, request: LLMRequest) -> LLMResponse: ...
