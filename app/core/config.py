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
    # RUNTIME connections use the NON-privileged app role (NOBYPASSRLS) — ADR-0015, O-6.
    database_url: str = "postgresql+asyncpg://decisionos_app:decisionos_app@db:5432/decisionos"
    # Owner/migration role — used ONLY by Alembic (never by api/worker at runtime).
    database_migration_url: str = "postgresql+asyncpg://decisionos:decisionos@db:5432/decisionos"
    # Non-privileged runtime role migrations create + grant (password from secret store in prod).
    db_app_role: str = "decisionos_app"
    db_app_password: SecretStr = SecretStr("decisionos_app")
    # NullPool avoids reusing connections across event loops (used by tests).
    db_pool_nullpool: bool = False
    redis_url: str = "redis://redis:6379/0"

    # --- Health ---
    readiness_timeout_seconds: float = 2.0

    # --- Auth / JWT (O-4, O-5) ---
    jwt_secret: SecretStr = SecretStr("dev-insecure-change-me")  # prod: required from secret store
    jwt_algorithm: str = "HS256"
    access_token_ttl_seconds: int = 900  # 15 minutes
    refresh_token_ttl_seconds: int = 2_592_000  # 30 days

    # --- Refresh/CSRF cookies (O-4) ---
    refresh_cookie_name: str = "decisionos_refresh"
    csrf_cookie_name: str = "decisionos_csrf"
    cookie_secure: bool = True  # False only for local http testing
    cookie_samesite: str = "lax"
    cookie_domain: str | None = None

    # --- Google OAuth/OIDC (O-2, O-10; provider-agnostic, Google first) ---
    google_client_id: str | None = None
    google_client_secret: SecretStr | None = None
    google_discovery_url: str = "https://accounts.google.com/.well-known/openid-configuration"
    oauth_redirect_base_url: str = "http://localhost:8000"

    # --- Rate limiting (Redis token bucket) ---
    rate_limit_enabled: bool = True
    rate_limit_auth_per_minute: int = 10  # per IP on pre-auth endpoints
    rate_limit_api_per_minute: int = 120  # per user/org on authenticated endpoints

    # --- CORS ---
    cors_allow_origins: list[str] = ["http://localhost:3000"]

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

    # --- Minimal AI safety boundary (M1.2 Batch 2; full subsystem is M3) ---
    pii_redaction_enabled: bool = True
    # Provider egress allow-list: the gateway refuses to call a provider not listed here.
    llm_allowed_providers: list[str] = ["fake", "gemini"]
    # Cap on model-bound text length after sanitization (defense-in-depth).
    llm_max_input_chars: int = 200_000

    # --- Provider timeouts / retries (M1.2 Gemini adapter, ADR-0016) ---
    gemini_timeout_seconds: float = 30.0
    gemini_max_retries: int = 2  # retryable errors only (timeouts / 5xx / rate limit)

    # --- Run orchestration (ADR-0014: DB state-machine + Redis queue) ---
    run_queue_key: str = "decisionos:runs"
    run_events_channel_prefix: str = "decisionos:run:"  # + "{run_id}:events"
    # Reaper: a run whose last event is older than this (and not terminal) is requeued.
    run_stage_timeout_seconds: int = 120
    # Stream tokens for SSE (short-lived, single-run, signed; NOT PII — [11 §11.3]).
    stream_token_ttl_seconds: int = 300

    # --- Cost governance (ADR-0016, [09]) ---
    # Per-run token budget; the gateway/pipeline fails a run that would exceed it.
    run_max_tokens: int = 200_000
    # Cumulative per-org (tenant) token budget fallback — used only when a plan does
    # not define a limit. Plans (app/billing) are the primary quota source (M3/M4).
    tenant_run_token_budget: int = 5_000_000

    # --- Real connector API keys (business-location domain) ---
    # Blank by default → those connectors report "not configured" and the pipeline
    # falls back to the illustrative stubs. Set a key to enable a real data source.
    # Server-side only; from the secret store in prod; never exposed to apps/web.
    places_api_key: SecretStr | None = None  # traffic + competition (e.g. Places/Maps)
    demographics_api_key: SecretStr | None = None  # area purchasing power / census
    listings_api_key: SecretStr | None = None  # commercial rent/sale listings

    # --- Billing (M4) — provider-independent; blank = mock/dev (never charges) ---
    # Server-side only; from the secret store in prod; never exposed to apps/web.
    stripe_secret_key: SecretStr | None = None
    # Estimated price per 1K tokens (USD) by model, "input,output". Best-effort
    # display only — verify against Google's current pricing. Unknown models → 0.
    llm_price_per_1k: dict[str, str] = {
        "gemini-2.5-flash": "0.00035,0.00105",
        "gemini-2.5-pro": "0.00125,0.005",
    }


@lru_cache
def get_settings() -> Settings:
    """Return the cached, validated settings singleton."""
    return Settings()
