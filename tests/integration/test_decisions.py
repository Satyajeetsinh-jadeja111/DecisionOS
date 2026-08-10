"""Decision CRUD + validation + RBAC (M1.1)."""

from __future__ import annotations

import uuid

from fastapi.testclient import TestClient

from app.core.security import create_access_token


def _owner(client: TestClient) -> tuple[str, dict[str, str]]:
    email = f"o{uuid.uuid4().hex}@example.com"
    access = client.post(
        "/v1/auth/signup", json={"email": email, "password": "password123", "name": "O"}
    ).json()["access_token"]
    me = client.get("/v1/me", headers={"Authorization": f"Bearer {access}"}).json()
    return access, me


def test_create_read_list_update_delete(client: TestClient) -> None:
    access, _ = _owner(client)
    h = {"Authorization": f"Bearer {access}"}

    created = client.post(
        "/v1/decisions",
        json={"title": "12 Oak St", "inputs": {"address": "  12 Oak St  ", "budget": 500000}},
        headers=h,
    )
    assert created.status_code == 201
    body = created.json()
    assert body["status"] == "ready"
    assert body["inputs"]["address"] == "12 Oak St"  # normalized
    assert body["subject"] == {"type": "property", "address": "12 Oak St"}
    decision_id = body["id"]

    assert client.get(f"/v1/decisions/{decision_id}", headers=h).status_code == 200
    listed = client.get("/v1/decisions", headers=h).json()
    assert any(d["id"] == decision_id for d in listed)

    patched = client.patch(
        f"/v1/decisions/{decision_id}", json={"title": "12 Oak Street"}, headers=h
    )
    assert patched.status_code == 200
    assert patched.json()["title"] == "12 Oak Street"

    assert client.delete(f"/v1/decisions/{decision_id}", headers=h).status_code == 204
    # Soft-deleted → no longer visible.
    assert client.get(f"/v1/decisions/{decision_id}", headers=h).status_code == 404
    assert all(d["id"] != decision_id for d in client.get("/v1/decisions", headers=h).json())


def test_invalid_inputs_rejected_and_not_persisted(client: TestClient) -> None:
    access, _ = _owner(client)
    h = {"Authorization": f"Bearer {access}"}
    # Missing required address → 422.
    bad = client.post("/v1/decisions", json={"title": "x", "inputs": {"budget": 1}}, headers=h)
    assert bad.status_code == 422
    # Unknown domain → 422.
    unknown = client.post(
        "/v1/decisions",
        json={"domain_key": "agriculture", "title": "x", "inputs": {"address": "1 A St"}},
        headers=h,
    )
    assert unknown.status_code == 422
    # Nothing persisted.
    assert client.get("/v1/decisions", headers=h).json() == []


def test_viewer_rbac(client: TestClient) -> None:
    access, me = _owner(client)
    org_id = uuid.UUID(me["org"]["id"])
    user_id = uuid.UUID(me["user"]["id"])
    viewer = create_access_token(user_id=user_id, org_id=org_id, role="viewer")
    vh = {"Authorization": f"Bearer {viewer}"}

    # Viewer cannot create.
    assert (
        client.post(
            "/v1/decisions", json={"title": "x", "inputs": {"address": "1 A St"}}, headers=vh
        ).status_code
        == 403
    )
    # But viewer can read (owner creates one first).
    oh = {"Authorization": f"Bearer {access}"}
    did = client.post(
        "/v1/decisions", json={"title": "y", "inputs": {"address": "2 B St"}}, headers=oh
    ).json()["id"]
    assert client.get("/v1/decisions", headers=vh).status_code == 200
    # Viewer cannot patch or delete.
    assert client.patch(f"/v1/decisions/{did}", json={"title": "z"}, headers=vh).status_code == 403
    assert client.delete(f"/v1/decisions/{did}", headers=vh).status_code == 403
