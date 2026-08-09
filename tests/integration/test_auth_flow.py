"""Signup / login / refresh / logout + refresh-reuse detection."""

from __future__ import annotations

import uuid

import pytest
from fastapi.testclient import TestClient

from app.core.errors import UnauthorizedError
from app.services import auth as auth_service


def _email() -> str:
    return f"u{uuid.uuid4().hex}@example.com"


def test_signup_me_login_refresh_logout(client: TestClient) -> None:
    email = _email()
    resp = client.post(
        "/v1/auth/signup", json={"email": email, "password": "password123", "name": "U"}
    )
    assert resp.status_code == 200
    access = resp.json()["access_token"]
    assert access
    assert client.cookies.get("decisionos_refresh")
    csrf = client.cookies.get("decisionos_csrf")
    assert csrf

    # /me reflects the new owner + personal org.
    me = client.get("/v1/me", headers={"Authorization": f"Bearer {access}"})
    assert me.status_code == 200
    body = me.json()
    assert body["user"]["email"] == email
    assert body["role"] == "owner"

    # login works.
    login = client.post("/v1/auth/login", json={"email": email, "password": "password123"})
    assert login.status_code == 200

    # refresh requires the CSRF header (double-submit).
    csrf = client.cookies.get("decisionos_csrf")
    no_csrf = client.post("/v1/auth/refresh")
    assert no_csrf.status_code == 403
    refreshed = client.post("/v1/auth/refresh", headers={"X-CSRF-Token": csrf})
    assert refreshed.status_code == 200
    assert refreshed.json()["access_token"]

    # logout.
    csrf = client.cookies.get("decisionos_csrf")
    out = client.post("/v1/auth/logout", headers={"X-CSRF-Token": csrf})
    assert out.status_code == 204


def test_login_rejects_bad_password(client: TestClient) -> None:
    email = _email()
    client.post("/v1/auth/signup", json={"email": email, "password": "password123", "name": "U"})
    resp = client.post("/v1/auth/login", json={"email": email, "password": "wrong-password"})
    assert resp.status_code == 401


async def test_refresh_reuse_revokes_family() -> None:
    tokens = await auth_service.signup(email=_email(), password="password123", name="U")
    original = tokens.refresh_token

    # First rotation succeeds.
    rotated = await auth_service.refresh(raw_refresh=original)
    assert rotated.access_token

    # Reusing the original (now-rotated) token is detected → 401.
    with pytest.raises(UnauthorizedError):
        await auth_service.refresh(raw_refresh=original)

    # And the whole family is revoked: the rotated token no longer works either.
    with pytest.raises(UnauthorizedError):
        await auth_service.refresh(raw_refresh=rotated.refresh_token)
