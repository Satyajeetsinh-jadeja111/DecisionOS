"""Google Gemini provider adapter (ADR-0016) — the ONLY module allowed to import
the ``google-genai`` SDK (enforced by import-linter, §15.5).

The rest of the app is provider-agnostic: this adapter converts a provider-neutral
``LLMRequest`` into a Gemini call and normalizes the response (text + token usage)
back into an ``LLMResponse``. It handles model-tier selection, system/user content,
structured-output hints, timeouts, bounded retries on retryable errors, and error
normalization.

The SDK is imported **lazily** (inside methods) so:
- importing this module never requires the SDK to be installed (tests inject a
  client and never touch the SDK), yet
- import-linter still sees the static ``from google import genai`` edge and keeps
  the boundary.

``DECISIONOS_GEMINI_API_KEY`` is server-side only, sourced from the secret store,
and is never logged.
"""

from __future__ import annotations

import asyncio
from typing import Any, Protocol

from app.core.config import get_settings
from app.llm_gateway.schemas import LLMRequest, LLMResponse, LLMUsage, ModelTier


class GeminiProviderError(Exception):
    """A non-retryable error from the Gemini provider (normalized)."""


class GeminiRetryableError(Exception):
    """A retryable error (timeout / 429 / 5xx) from the Gemini provider."""


class _GenAIClient(Protocol):
    """The subset of the google-genai client surface this adapter uses.

    Declaring it as a Protocol lets tests inject a fake client with no SDK present.
    """

    @property
    def models(self) -> Any: ...


class GeminiProvider:
    name = "gemini"

    def __init__(
        self,
        *,
        api_key: str,
        model_fast: str,
        model_strong: str,
        client: _GenAIClient | None = None,
        timeout_seconds: float = 30.0,
        max_retries: int = 2,
    ) -> None:
        self._model_fast = model_fast
        self._model_strong = model_strong
        self._timeout = timeout_seconds
        self._max_retries = max(1, max_retries)
        self._client = client if client is not None else self._build_client(api_key)

    @staticmethod
    def _build_client(api_key: str) -> _GenAIClient:
        # Lazy SDK import: keeps the module importable without the SDK and confines
        # the google-genai dependency to this file (ADR-0016).
        from google import genai

        client: _GenAIClient = genai.Client(api_key=api_key)
        return client

    def _model_for(self, tier: ModelTier) -> str:
        return self._model_strong if tier is ModelTier.STRONG else self._model_fast

    async def complete(self, request: LLMRequest) -> LLMResponse:
        model = self._model_for(request.tier)
        config = self._build_config(request)
        last_error: Exception | None = None
        for _ in range(self._max_retries):
            try:
                raw = await asyncio.wait_for(
                    asyncio.to_thread(
                        self._client.models.generate_content,
                        model=model,
                        contents=request.prompt,
                        config=config,
                    ),
                    timeout=self._timeout,
                )
                return self._to_response(raw, model)
            except asyncio.TimeoutError as exc:  # noqa: UP041  (distinct class on py310)
                last_error = GeminiRetryableError("gemini request timed out")
                last_error.__cause__ = exc
            except Exception as exc:  # normalize SDK errors
                normalized = self._normalize_error(exc)
                if isinstance(normalized, GeminiRetryableError):
                    last_error = normalized
                    continue
                raise normalized from exc
        raise (last_error or GeminiProviderError("gemini request failed"))

    def _build_config(self, request: LLMRequest) -> dict[str, Any]:
        config: dict[str, Any] = {}
        if request.system:
            config["system_instruction"] = request.system
        if request.max_output_tokens:
            config["max_output_tokens"] = request.max_output_tokens
        # Structured-output hint: the gateway validates JSON, so ask for JSON when a
        # purpose that expects structure is set. Free-text purposes stay unset.
        if request.purpose in {"verdict", "extract", "reason", "planner"}:
            config["response_mime_type"] = "application/json"
        return config

    @staticmethod
    def _to_response(raw: Any, model: str) -> LLMResponse:
        text = getattr(raw, "text", None)
        if text is None:
            raise GeminiProviderError("gemini response had no text")
        usage_meta = getattr(raw, "usage_metadata", None)
        usage = LLMUsage(
            input_tokens=int(getattr(usage_meta, "prompt_token_count", 0) or 0),
            output_tokens=int(getattr(usage_meta, "candidates_token_count", 0) or 0),
            model=model,
        )
        return LLMResponse(text=str(text), usage=usage)

    @staticmethod
    def _normalize_error(exc: Exception) -> Exception:
        """Map an SDK exception to a retryable / non-retryable normalized error."""
        code = getattr(exc, "code", None) or getattr(exc, "status_code", None)
        try:
            code_int = int(code) if code is not None else None
        except (TypeError, ValueError):
            code_int = None
        if code_int in {429, 500, 502, 503, 504}:
            return GeminiRetryableError(f"gemini retryable error (code={code_int})")
        return GeminiProviderError("gemini provider error")


def build_gemini_provider() -> GeminiProvider:
    """Factory used by the gateway registry. Fails clearly if no key is configured."""
    settings = get_settings()
    if settings.gemini_api_key is None or not settings.gemini_api_key.get_secret_value():
        raise RuntimeError(
            "DECISIONOS_GEMINI_API_KEY is not configured; the Gemini provider is unavailable"
        )
    return GeminiProvider(
        api_key=settings.gemini_api_key.get_secret_value(),
        model_fast=settings.gemini_model,
        model_strong=settings.gemini_model_reasoning,
        timeout_seconds=settings.gemini_timeout_seconds,
        max_retries=settings.gemini_max_retries,
    )
