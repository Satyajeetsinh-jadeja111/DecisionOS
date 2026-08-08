"""Typed application settings (12-factor, env-driven).

Settings load from environment variables prefixed ``DECISIONOS_`` (and an optional
local ``.env``). Secrets are never hard-coded; in production the values come from
the managed secret store (docs-v2/13-devops.md, docs-v2/08-safety-and-security.md).

The database/redis URLs carry dev defaults that match the docker-compose service
names so the stack is runnable out of the box; production overrides them via env.
Invalid configuration fails fast with a clear Pydantic error (Track B1).
"""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

Environment = Literal["local", "preview", "production"]


class Settings(BaseSettings):
    """Validated, immutable-at-runtime application configuration."""

    model_config = SettingsConfigDict(
        env_prefix="DECISIONOS_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # --- Core ---
    environment: Environment = "local"
    log_level: str = "INFO"
    log_json: bool = True
    api_v1_prefix: str = "/v1"
    service_name: str = "decisionos-api"
    version: str = "0.1.0"

    # --- Datastores (dev defaults match docker-compose; overridden by env in prod) ---
    database_url: str = "postgresql+asyncpg://decisionos:decisionos@db:5432/decisionos"
    redis_url: str = "redis://redis:6379/0"

    # --- Health ---
    readiness_timeout_seconds: float = 2.0

    # --- LLM provider (names only; the Gemini adapter is implemented in M1.2 — ADR-0016) ---
    # The application stays provider-agnostic; Gemini is the concrete MVP provider,
    # accessed ONLY through app/llm_gateway. These settings are NOT consumed yet.
    llm_provider: str = "gemini"
    # Secret: provided by env/secret store; blank by default; never logged (SecretStr
    # masks it in reprs/logs) and never exposed to apps/web.
    gemini_api_key: SecretStr | None = None
    # Model IDs are configurable recommendations, not hard-coded behavior. Confirm
    # against Google's current Gemini API model list when the adapter is built (M1.2).
    gemini_model: str = "gemini-2.5-flash"
    gemini_model_reasoning: str = "gemini-2.5-pro"


@lru_cache
def get_settings() -> Settings:
    """Return the cached, validated settings singleton."""
    return Settings()
