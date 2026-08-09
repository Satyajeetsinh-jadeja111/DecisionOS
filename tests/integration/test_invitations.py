"""Invite + accept flow (exercises the invitation token-scoped RLS path)."""

from __future__ import annotations

import uuid

from fastapi.testclient import TestClient


def _signup(client: TestClient, name: str) -> tuple[str, dict[str, str]]:
    email = f"{name}{uuid.uuid4().hex}@example.com"
    resp = client.post(
        "/v1/auth/signup", json={"email": email, "password": "password123", "name": name}
    )
    access = resp.json()["access_token"]
    me = client.get("/v1/me", headers={"Authorization": f"Bearer {access}"}).json()
    return access, me


def test_owner_invites_and_member_accepts(client: TestClient) -> None:
    owner_access, owner_me = _signup(client, "owner")

    # Owner creates an invitation.
    invite = client.post(
        "/v1/org/invites",
        json={"email": "invitee@example.com", "role": "member"},
        headers={"Authorization": f"Bearer {owner_access}"},
    )
    assert invite.status_code == 200
    token = invite.json()["token"]

    # A second user accepts it.
    member_access, _ = _signup(client, "member")
    accept = client.post(
        f"/v1/invites/{token}/accept",
        headers={"Authorization": f"Bearer {member_access}"},
    )
    assert accept.status_code == 200
    assert accept.json()["org_id"] == owner_me["org"]["id"]
    assert accept.json()["role"] == "member"

    # The owner's org now has two members.
    members = client.get(
        "/v1/org/members", headers={"Authorization": f"Bearer {owner_access}"}
    ).json()
    assert len(members) == 2

    # Accepting again is rejected (already a member).
    again = client.post(
        f"/v1/invites/{token}/accept",
        headers={"Authorization": f"Bearer {member_access}"},
    )
    assert again.status_code == 409
