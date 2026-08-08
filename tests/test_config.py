"""Settings load, override, and fail-fast on invalid config (Track B1)."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_defaults_load() -> None:
    settings = Settings()
    assert settings.environment == "local"
    assert settings.api_v1_prefix == "/v1"
    assert settings.database_url.startswith("postgresql+asyncpg://")


def test_env_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DECISIONOS_LOG_LEVEL", "DEBUG")
    assert Settings().log_level == "DEBUG"


def test_invalid_environment_fails_fast(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DECISIONOS_ENVIRONMENT", "staging")
    with pytest.raises(ValidationError):
        Settings()
