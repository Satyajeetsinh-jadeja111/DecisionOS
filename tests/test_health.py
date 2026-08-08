"""Health endpoints + request-id header (Tracks G1, G4)."""

from __future__ import annotations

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


def test_ready_reports_dependency_status_honestly(client: TestClient) -> None:
    # No Postgres/Redis is reachable in the unit environment, so readiness must
    # report an honest 503 with per-dependency check results (not a fake 200).
    resp = client.get("/v1/health/ready")
    assert resp.status_code == 503
    body = resp.json()
    assert body["status"] == "not_ready"
    assert set(body["checks"]) == {"database", "redis"}
    assert body["checks"]["database"] is False
    assert body["checks"]["redis"] is False
