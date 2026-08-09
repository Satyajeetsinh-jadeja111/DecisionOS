"""Cross-tenant isolation — enforced by PostgreSQL RLS, not application code.

Proves, across the API, a direct store operation, and a worker task, that:
  1. Tenant A cannot read Tenant B's data.
  2. Tenant A cannot modify Tenant B's data.
  3. Tenant B cannot read Tenant A's data.
  4. A worker task cannot bypass isolation.
  5. Removing the tenant context makes even own-tenant reads return nothing
     (the negative guard: RLS is DB-enforced, not app-side filtering).
"""

from __future__ import annotations

import uuid

import pytest
from fastapi.testclient import TestClient

from app.core.security import create_access_token
from app.store.repositories import orgs
from app.store.session import tenant_session
from app.worker import run_in_tenant
from tests.integration.helpers import seed_org


async def test_store_read_isolation_both_directions() -> None:
    org_a, _ = await seed_org("A")
    org_b, _ = await seed_org("B")

    async with tenant_session(org_id=org_a) as s:
        assert len(await orgs.list_members(s, org_a)) == 1  # A sees A
        assert await orgs.list_members(s, org_b) == []  # A cannot read B

    async with tenant_session(org_id=org_b) as s:
        assert len(await orgs.list_members(s, org_b)) == 1  # B sees B
        assert await orgs.list_members(s, org_a) == []  # B cannot read A


async def test_store_write_isolation() -> None:
    org_a, _ = await seed_org("A")
    org_b, user_b = await seed_org("B")
    # As tenant A, writing into tenant B violates the RLS WITH CHECK policy.
    with pytest.raises(Exception):  # noqa: B017 - asyncpg RLS violation
        async with tenant_session(org_id=org_a) as s:
            await orgs.create_membership(s, org_id=org_b, user_id=user_b, role="member")


async def test_worker_cannot_cross_tenant() -> None:
    org_a, _ = await seed_org("A")
    org_b, _ = await seed_org("B")

    async def work(session: object) -> list[object]:
        return await orgs.list_members(session, org_b)  # type: ignore[arg-type]

    result = await run_in_tenant(org_a, work)
    assert result == []  # a worker task under A's context cannot read B


async def test_negative_guard_no_context_denies_all() -> None:
    org_a, _ = await seed_org("A")
    # With no tenant context, PostgreSQL denies by default (0 rows). If this returned
    # A's row, isolation would be app-side only — this guard proves it is DB-enforced.
    async with tenant_session() as s:
        assert await orgs.list_members(s, org_a) == []


def test_api_read_isolation(client: TestClient) -> None:
    # Two independent signups create two orgs; each token only sees its own members.
    a = client.post(
        "/v1/auth/signup",
        json={"email": f"a{uuid.uuid4().hex}@x.com", "password": "password123", "name": "A"},
    ).json()["access_token"]
    b = client.post(
        "/v1/auth/signup",
        json={"email": f"b{uuid.uuid4().hex}@x.com", "password": "password123", "name": "B"},
    ).json()["access_token"]

    members_a = client.get("/v1/org/members", headers={"Authorization": f"Bearer {a}"}).json()
    members_b = client.get("/v1/org/members", headers={"Authorization": f"Bearer {b}"}).json()
    assert len(members_a) == 1
    assert len(members_b) == 1
    # The two orgs' members are disjoint.
    assert members_a[0]["user_id"] != members_b[0]["user_id"]

    # A forged token claiming another org id but for user A still only sees rows the
    # RLS lets that org see — never a mix. (Belt-and-suspenders: org context = token org.)
    forged = create_access_token(
        user_id=uuid.UUID(members_a[0]["user_id"]),
        org_id=uuid.uuid4(),  # random org the user is not in
        role="owner",
    )
    forged_members = client.get("/v1/org/members", headers={"Authorization": f"Bearer {forged}"})
    assert forged_members.json() == []  # unknown org context → RLS returns nothing
