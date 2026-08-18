"""LLM gateway: fake provider + output-schema validation (Batch 1; no DB, no network)."""

from __future__ import annotations

import pytest
from pydantic import BaseModel

from app.core.config import get_settings
from app.llm_gateway import (
    LLMRequest,
    ModelTier,
    OutputValidationError,
    build_gateway,
    get_gateway,
)
from app.llm_gateway.providers.fake import FakeProvider


class _PlanOut(BaseModel):
    items: list[str]


async def test_free_text_completion() -> None:
    gw = build_gateway(FakeProvider(default="hello world"))
    resp = await gw.complete(LLMRequest(tier=ModelTier.FAST, prompt="hi"))
    assert resp.text == "hello world"
    assert resp.data is None
    assert resp.usage.total_tokens > 0
    assert resp.usage.model == "fake-fast"


async def test_structured_output_validates() -> None:
    gw = build_gateway(FakeProvider(responses={"planner": '{"items": ["a", "b"]}'}))
    resp = await gw.complete(
        LLMRequest(tier=ModelTier.STRONG, prompt="plan", purpose="planner"),
        response_model=_PlanOut,
    )
    assert resp.data == {"items": ["a", "b"]}


async def test_invalid_json_raises() -> None:
    gw = build_gateway(FakeProvider(responses={"planner": "not json"}))
    with pytest.raises(OutputValidationError):
        await gw.complete(
            LLMRequest(tier=ModelTier.FAST, prompt="p", purpose="planner"),
            response_model=_PlanOut,
        )


async def test_schema_mismatch_raises() -> None:
    gw = build_gateway(FakeProvider(responses={"planner": '{"wrong": 1}'}))
    with pytest.raises(OutputValidationError):
        await gw.complete(
            LLMRequest(tier=ModelTier.FAST, prompt="p", purpose="planner"),
            response_model=_PlanOut,
        )


def test_get_gateway_resolves_registered_provider(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DECISIONOS_LLM_PROVIDER", "fake")
    get_settings.cache_clear()
    get_gateway.cache_clear()
    try:
        assert get_gateway().provider_name == "fake"
    finally:
        get_settings.cache_clear()
        get_gateway.cache_clear()


def test_get_gateway_gemini_without_key_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    # Gemini is registered (ADR-0016), but building it fails clearly without a key —
    # so tests/CI never accidentally construct a real-provider gateway.
    monkeypatch.setenv("DECISIONOS_LLM_PROVIDER", "gemini")
    # Force "no usable key" even if a real key is present in a local .env file
    # (an empty OS env var overrides the .env value in pydantic-settings).
    monkeypatch.setenv("DECISIONOS_GEMINI_API_KEY", "")
    get_settings.cache_clear()
    get_gateway.cache_clear()
    try:
        with pytest.raises(RuntimeError):
            get_gateway()
    finally:
        get_settings.cache_clear()
        get_gateway.cache_clear()
