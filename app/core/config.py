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


@lru_cache
def get_settings() -> Settings:
    """Return the cached, validated settings singleton."""
    return Settings()
