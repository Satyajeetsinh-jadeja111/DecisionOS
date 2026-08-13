"""The LLM/Tool Gateway — the single choke point for model access (ADR-0009).

Batch 1 provides: provider routing (via a registry), and **output-schema
validation** (parse JSON + validate against a Pydantic model). Minimal safety
hooks (Batch 2) and per-run budget enforcement (Batch 9) attach here later. The
gateway is provider-agnostic; only ``providers/gemini.py`` imports the SDK.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from functools import lru_cache

from pydantic import BaseModel
from pydantic import ValidationError as PydanticValidationError

from app.core.config import get_settings
from app.llm_gateway.providers.base import LLMProvider
from app.llm_gateway.providers.fake import FakeProvider
from app.llm_gateway.providers.gemini import build_gemini_provider
from app.llm_gateway.schemas import LLMRequest, LLMResponse
from app.safety import check_provider_allowed, redact_pii, sanitize_text


class OutputValidationError(Exception):
    """Model output was not valid JSON or did not match the requested schema."""


class EmptyRequestError(Exception):
    """The request had no prompt content after validation."""


class Gateway:
    def __init__(self, provider: LLMProvider) -> None:
        self._provider = provider

    @property
    def provider_name(self) -> str:
        return self._provider.name

    async def complete(
        self, request: LLMRequest, *, response_model: type[BaseModel] | None = None
    ) -> LLMResponse:
        # Order: request validation -> sanitization -> PII redaction -> egress
        # policy -> provider call -> output validation. (Budget lands in Batch 9.)
        self._validate_request(request)
        safe_request = self._apply_input_safety(request)
        settings = get_settings()
        check_provider_allowed(self._provider.name, settings.llm_allowed_providers)
        response = await self._provider.complete(safe_request)
        if response_model is not None:
            response.data = self._validate_output(response.text, response_model)
        return response

    @staticmethod
    def _validate_request(request: LLMRequest) -> None:
        if not request.prompt.strip():
            raise EmptyRequestError("request prompt is empty")

    @staticmethod
    def _apply_input_safety(request: LLMRequest) -> LLMRequest:
        """Sanitize then PII-redact all model-bound text BEFORE the provider call.

        Returns a new request; the provider never receives the original unredacted
        text when redaction is enabled.
        """
        settings = get_settings()
        max_chars = settings.llm_max_input_chars

        def _clean(value: str | None) -> str | None:
            if value is None:
                return None
            cleaned = sanitize_text(value, max_chars=max_chars)
            if settings.pii_redaction_enabled:
                cleaned, _ = redact_pii(cleaned)
            return cleaned

        return request.model_copy(
            update={"prompt": _clean(request.prompt) or "", "system": _clean(request.system)}
        )

    @staticmethod
    def _validate_output(text: str, response_model: type[BaseModel]) -> dict[str, object]:
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError as exc:
            raise OutputValidationError("model output is not valid JSON") from exc
        try:
            validated = response_model.model_validate(parsed)
        except PydanticValidationError as exc:
            raise OutputValidationError("model output failed schema validation") from exc
        return validated.model_dump()


def build_gateway(provider: LLMProvider) -> Gateway:
    """Build a gateway around an explicit provider (used by tests)."""
    return Gateway(provider)


_PROVIDER_FACTORIES: dict[str, Callable[[], LLMProvider]] = {
    "fake": FakeProvider,
    "gemini": build_gemini_provider,  # ADR-0016; raises if no API key is configured
}


def register_provider_factory(name: str, factory: Callable[[], LLMProvider]) -> None:
    _PROVIDER_FACTORIES[name] = factory


@lru_cache
def get_gateway() -> Gateway:
    """Return the cached gateway for the configured provider (``DECISIONOS_LLM_PROVIDER``)."""
    name = get_settings().llm_provider
    factory = _PROVIDER_FACTORIES.get(name)
    if factory is None:
        raise RuntimeError(f"no LLM provider registered for {name!r}")
    return Gateway(factory())
