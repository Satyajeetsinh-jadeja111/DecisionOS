"""Rate limiting: the limiter blocks, and the auth endpoint returns 429 + Retry-After."""

from __future__ import annotations

import uuid

import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.core.ratelimit import check_rate_limit


async def test_check_rate_limit_blocks_after_limit() -> None:
    key = f"test:{uuid.uuid4().hex}"
    outcomes = [await check_rate_limit(key, limit=3) for _ in range(4)]
    assert [allowed for allowed, _ in outcomes] == [True, True, True, False]
    assert outcomes[3][1] > 0  # Retry-After seconds


def test_auth_endpoint_returns_429(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DECISIONOS_RATE_LIMIT_ENABLED", "true")
    monkeypatch.setenv("DECISIONOS_RATE_LIMIT_AUTH_PER_MINUTE", "2")
    get_settings.cache_clear()
    try:
        statuses = [
            client.post(
                "/v1/auth/login",
                json={"email": "nobody@example.com", "password": "password123"},
            )
            for _ in range(4)
        ]
        codes = [r.status_code for r in statuses]
        assert 429 in codes
        limited = next(r for r in statuses if r.status_code == 429)
        assert limited.headers.get("Retry-After")
    finally:
        get_settings.cache_clear()
