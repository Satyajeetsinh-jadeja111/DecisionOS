"""Server-side RBAC: Viewer cannot perform Owner-only actions."""

from __future__ import annotations

import uuid

from fastapi.testclient import TestClient

from app.core.security import create_access_token


def test_viewer_cannot_manage_org(client: TestClient) -> None:
    email = f"o{uuid.uuid4().hex}@example.com"
    signup = client.post(
        "/v1/auth/signup", json={"email": email, "password": "password123", "name": "O"}
    )
    owner_access = signup.json()["access_token"]
    me = client.get("/v1/me", headers={"Authorization": f"Bearer {owner_access}"}).json()
    org_id = uuid.UUID(me["org"]["id"])
    user_id = uuid.UUID(me["user"]["id"])

    # Owner can update the org.
    ok = client.patch(
        "/v1/org", json={"name": "Renamed"}, headers={"Authorization": f"Bearer {owner_access}"}
    )
    assert ok.status_code == 200
    assert ok.json()["name"] == "Renamed"

    # A validly-signed token with role=viewer is rejected server-side (403).
    viewer = create_access_token(user_id=user_id, org_id=org_id, role="viewer")
    forbidden = client.patch(
        "/v1/org", json={"name": "Nope"}, headers={"Authorization": f"Bearer {viewer}"}
    )
    assert forbidden.status_code == 403

    # And a viewer cannot invite.
    invite = client.post(
        "/v1/org/invites",
        json={"email": "x@example.com", "role": "member"},
        headers={"Authorization": f"Bearer {viewer}"},
    )
    assert invite.status_code == 403
