"""Readiness against real PostgreSQL + Redis (Track G1 integration)."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_ready_with_real_dependencies(client: TestClient) -> None:
    resp = client.get("/v1/health/ready")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ready"
    assert body["checks"] == {"database": True, "redis": True}
