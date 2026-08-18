"""Gemini adapter units — with an INJECTED fake client (no SDK, no network, no key).

Proves the production adapter's request conversion, model-tier selection, usage
extraction, retry-on-retryable, and error normalization without ever calling a real
model (U-3: no real Gemini in automated tests).
"""

from __future__ import annotations

from typing import Any

import pytest

from app.llm_gateway.providers.gemini import (
    GeminiProvider,
    GeminiProviderError,
    build_gemini_provider,
)
from app.llm_gateway.schemas import LLMRequest, ModelTier


class _FakeUsage:
    def __init__(self, prompt: int, candidates: int) -> None:
        self.prompt_token_count = prompt
        self.candidates_token_count = candidates


class _FakeResponse:
    def __init__(self, text: str, prompt: int = 10, candidates: int = 5) -> None:
        self.text = text
        self.usage_metadata = _FakeUsage(prompt, candidates)


class _FakeModels:
    def __init__(self, outer: _FakeClient) -> None:
        self._outer = outer

    def generate_content(self, *, model: str, contents: str, config: dict[str, Any]) -> Any:
        self._outer.calls.append({"model": model, "contents": contents, "config": config})
        if self._outer.fail_times > 0:
            self._outer.fail_times -= 1
            raise self._outer.error
        return _FakeResponse(self._outer.text)


class _FakeClient:
    def __init__(
        self, text: str = '{"verdict": "buy"}', fail_times: int = 0, error: Exception | None = None
    ) -> None:
        self.text = text
        self.fail_times = fail_times
        self.error = error or RuntimeError("boom")
        self.calls: list[dict[str, Any]] = []
        self.models = _FakeModels(self)


def _provider(client: _FakeClient) -> GeminiProvider:
    return GeminiProvider(
        api_key="unused",
        model_fast="gemini-2.5-flash",
        model_strong="gemini-2.5-pro",
        client=client,
        timeout_seconds=5.0,
        max_retries=3,
    )


class _CodedError(Exception):
    def __init__(self, code: int) -> None:
        super().__init__(f"code {code}")
        self.code = code


async def test_completes_and_extracts_usage() -> None:
    client = _FakeClient(text='{"verdict": "buy"}')
    resp = await _provider(client).complete(
        LLMRequest(tier=ModelTier.STRONG, prompt="assess", purpose="verdict")
    )
    assert resp.text == '{"verdict": "buy"}'
    assert resp.usage.input_tokens == 10
    assert resp.usage.output_tokens == 5
    assert resp.usage.model == "gemini-2.5-pro"  # STRONG tier


async def test_model_tier_selection_and_json_hint() -> None:
    client = _FakeClient()
    await _provider(client).complete(
        LLMRequest(tier=ModelTier.FAST, prompt="x", purpose="verdict", system="sys")
    )
    call = client.calls[0]
    assert call["model"] == "gemini-2.5-flash"  # FAST tier
    assert call["config"]["response_mime_type"] == "application/json"  # structured purpose
    assert call["config"]["system_instruction"] == "sys"


async def test_retries_then_succeeds_on_retryable_error() -> None:
    client = _FakeClient(fail_times=1, error=_CodedError(503))
    resp = await _provider(client).complete(LLMRequest(tier=ModelTier.FAST, prompt="x"))
    assert resp.text is not None
    assert len(client.calls) == 2  # one failure + one success


async def test_non_retryable_error_normalized_and_raised() -> None:
    client = _FakeClient(fail_times=99, error=_CodedError(400))
    with pytest.raises(GeminiProviderError):
        await _provider(client).complete(LLMRequest(tier=ModelTier.FAST, prompt="x"))
    assert len(client.calls) == 1  # not retried


def test_build_gemini_provider_requires_key(monkeypatch: pytest.MonkeyPatch) -> None:
    from app.core.config import get_settings

    # Empty OS env var overrides any real key in a local .env (pydantic-settings
    # precedence), so the "no key configured" path is exercised hermetically.
    monkeypatch.setenv("DECISIONOS_GEMINI_API_KEY", "")
    get_settings.cache_clear()
    try:
        with pytest.raises(RuntimeError):
            build_gemini_provider()
    finally:
        get_settings.cache_clear()
