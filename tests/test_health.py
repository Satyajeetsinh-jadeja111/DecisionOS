"""Health endpoints + request-id header (Tracks G1, G4)."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


def test_live_ok(client: TestClient) -> None:
    resp = client.get("/v1/health/live")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}
    # Request-id middleware echoes a correlation id on every response.
    assert resp.headers.get("X-Request-ID")


def test_root_ok(client: TestClient) -> None:
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_ready_down(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    # Deterministic unit test of the "dependency down" path (no real DB needed).
    import app.api.health as health

    async def _false(timeout: float) -> bool:
        return False

    monkeypatch.setattr(health, "check_database", _false)
    monkeypatch.setattr(health, "check_redis", _false)
    resp = client.get("/v1/health/ready")
    assert resp.status_code == 503
    body = resp.json()
    assert body["status"] == "not_ready"
    assert body["checks"] == {"database": False, "redis": False}


def test_ready_up(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    import app.api.health as health

    async def _true(timeout: float) -> bool:
        return True

    monkeypatch.setattr(health, "check_database", _true)
    monkeypatch.setattr(health, "check_redis", _true)
    resp = client.get("/v1/health/ready")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ready"
