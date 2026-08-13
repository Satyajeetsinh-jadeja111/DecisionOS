"""Deterministic fake provider for tests (no network, no SDK, no cost).

Returns canned text keyed by request ``purpose`` so pipeline stages can be tested
end-to-end without calling a real model. This is the ONLY provider used in
automated tests and CI (U-3).
"""

from __future__ import annotations

from app.llm_gateway.schemas import LLMRequest, LLMResponse, LLMUsage

# Built-in deterministic responses so the full pipeline runs with a bare
# ``FakeProvider()`` (i.e. ``DECISIONOS_LLM_PROVIDER=fake``) — no per-test wiring
# needed. Explicit ``responses`` passed to the constructor override these.
_BUILTIN_RESPONSES: dict[str, str] = {
    # Reasoning role: a candidate verdict (validated against VERDICTS by the caller).
    "verdict": (
        '{"verdict": "buy_with_caution", '
        '"rationale": "Title and zoning are clear; noted risks warrant caution."}'
    ),
    # Reporter role: a free-text executive summary.
    "report": (
        "Based on the gathered evidence, the property is a reasonable purchase with "
        "some risks to confirm before proceeding."
    ),
}


class FakeProvider:
    name = "fake"

    def __init__(self, responses: dict[str, str] | None = None, default: str = "{}") -> None:
        # Map request.purpose -> canned raw text (usually JSON). Explicit responses
        # take precedence over the built-in deterministic defaults.
        self._responses = {**_BUILTIN_RESPONSES, **(responses or {})}
        self._default = default

    def set_response(self, purpose: str, text: str) -> None:
        self._responses[purpose] = text

    async def complete(self, request: LLMRequest) -> LLMResponse:
        text = self._responses.get(request.purpose or "", self._default)
        usage = LLMUsage(
            input_tokens=max(1, len(request.prompt) // 4),
            output_tokens=max(1, len(text) // 4),
            model=f"fake-{request.tier.value}",
        )
        return LLMResponse(text=text, usage=usage)
