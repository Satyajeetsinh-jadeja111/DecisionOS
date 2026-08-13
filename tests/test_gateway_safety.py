"""Gateway safety integration (Batch 2): the provider receives sanitized + redacted
content, egress is enforced, empty requests fail closed, and output validation
still fails closed. No DB, no network.
"""

from __future__ import annotations

import pytest
from pydantic import BaseModel

from app.llm_gateway import (
    EmptyRequestError,
    LLMRequest,
    ModelTier,
    OutputValidationError,
    build_gateway,
)
from app.llm_gateway.schemas import LLMResponse, LLMUsage
from app.safety import EgressNotAllowedError


class _SpyProvider:
    def __init__(self, name: str = "fake", text: str = "{}") -> None:
        self.name = name
        self._text = text
        self.last_request: LLMRequest | None = None

    async def complete(self, request: LLMRequest) -> LLMResponse:
        self.last_request = request
        return LLMResponse(text=self._text, usage=LLMUsage(model=f"{self.name}"))


async def test_provider_receives_redacted_content_not_original() -> None:
    spy = _SpyProvider()
    gw = build_gateway(spy)
    await gw.complete(
        LLMRequest(tier=ModelTier.FAST, prompt="owner email owner@example.com about 12 Oak St")
    )
    assert spy.last_request is not None
    assert "owner@example.com" not in spy.last_request.prompt
    assert "[REDACTED_EMAIL]" in spy.last_request.prompt
    assert "12 Oak St" in spy.last_request.prompt  # deliberate subject preserved


async def test_control_chars_sanitized_before_provider() -> None:
    spy = _SpyProvider()
    gw = build_gateway(spy)
    await gw.complete(LLMRequest(tier=ModelTier.FAST, prompt="hello\x00\x07world"))
    assert spy.last_request is not None
    assert spy.last_request.prompt == "helloworld"


async def test_unapproved_provider_rejected_before_call() -> None:
    spy = _SpyProvider(name="evil")
    gw = build_gateway(spy)
    with pytest.raises(EgressNotAllowedError):
        await gw.complete(LLMRequest(tier=ModelTier.FAST, prompt="hi"))
    assert spy.last_request is None  # provider never called (fail closed)


async def test_empty_prompt_fails_closed() -> None:
    spy = _SpyProvider()
    gw = build_gateway(spy)
    with pytest.raises(EmptyRequestError):
        await gw.complete(LLMRequest(tier=ModelTier.FAST, prompt="   "))
    assert spy.last_request is None


class _Out(BaseModel):
    verdict: str


async def test_output_validation_still_fails_closed() -> None:
    gw = build_gateway(_SpyProvider(text="not json"))
    with pytest.raises(OutputValidationError):
        await gw.complete(
            LLMRequest(tier=ModelTier.STRONG, prompt="x", purpose="reason"), response_model=_Out
        )
    gw2 = build_gateway(_SpyProvider(text='{"wrong": 1}'))
    with pytest.raises(OutputValidationError):
        await gw2.complete(
            LLMRequest(tier=ModelTier.STRONG, prompt="x", purpose="reason"), response_model=_Out
        )


async def test_valid_structured_output_passes() -> None:
    gw = build_gateway(_SpyProvider(text='{"verdict": "buy"}'))
    resp = await gw.complete(
        LLMRequest(tier=ModelTier.STRONG, prompt="x", purpose="reason"), response_model=_Out
    )
    assert resp.data == {"verdict": "buy"}
