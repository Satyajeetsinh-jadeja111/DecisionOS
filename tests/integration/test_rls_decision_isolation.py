"""Cross-tenant isolation for the M1.1 decision-side tables — PostgreSQL-enforced.

Covers `decision` (via API + store) and the D-2 extensions `claim_evidence` /
`run_event` (via store), plus the no-context deny-by-default guard.
"""

from __future__ import annotations

import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.models import ClaimEvidence, Decision, RunEvent
from app.store.repositories import decisions as decisions_repo
from app.store.session import tenant_session
from tests.integration.helpers import seed_org, seed_run_graph


async def _count(session: object, model: type) -> int:
    result = await session.execute(select(func.count()).select_from(model))  # type: ignore[union-attr]
    return int(result.scalar_one())


async def test_decision_store_isolation_both_directions() -> None:
    org_a, _ = await seed_org("A")
    org_b, _ = await seed_org("B")
    async with tenant_session(org_id=org_a) as s:
        await decisions_repo.create(
            s, org_id=org_a, domain_key="property", title="A", inputs={}, subject={}, status="ready"
        )
    async with tenant_session(org_id=org_b) as s:
        await decisions_repo.create(
            s, org_id=org_b, domain_key="property", title="B", inputs={}, subject={}, status="ready"
        )
    async with tenant_session(org_id=org_a) as s:
        assert len(await decisions_repo.list_for_org(s, org_a)) == 1
        assert await decisions_repo.list_for_org(s, org_b) == []  # A cannot read B


async def test_d2_tables_isolated_claim_evidence_and_run_event() -> None:
    org_a, _ = await seed_org("A")
    org_b, _ = await seed_org("B")
    await seed_run_graph(org_a)
    await seed_run_graph(org_b)
    # Under tenant A, only A's claim_evidence + run_event rows are visible.
    async with tenant_session(org_id=org_a) as s:
        assert await _count(s, ClaimEvidence) == 1
        assert await _count(s, RunEvent) == 1
    # No context → deny by default (RLS is DB-enforced, not app-side).
    async with tenant_session() as s:
        assert await _count(s, ClaimEvidence) == 0
        assert await _count(s, RunEvent) == 0
        assert await _count(s, Decision) == 0


async def test_decision_write_isolation() -> None:
    org_a, _ = await seed_org("A")
    org_b, _ = await seed_org("B")
    # As tenant A, inserting a decision into tenant B violates the RLS WITH CHECK.
    with pytest.raises(Exception):  # noqa: B017 - asyncpg RLS violation
        async with tenant_session(org_id=org_a) as s:
            await decisions_repo.create(
                s,
                org_id=org_b,
                domain_key="property",
                title="X",
                inputs={},
                subject={},
                status="ready",
            )


def test_decision_api_isolation(client: TestClient) -> None:
    def _signup() -> str:
        email = f"u{uuid.uuid4().hex}@example.com"
        return client.post(
            "/v1/auth/signup", json={"email": email, "password": "password123", "name": "U"}
        ).json()["access_token"]

    a, b = _signup(), _signup()
    client.post(
        "/v1/decisions",
        json={"title": "A1", "inputs": {"address": "1 A St"}},
        headers={"Authorization": f"Bearer {a}"},
    )
    client.post(
        "/v1/decisions",
        json={"title": "B1", "inputs": {"address": "1 B St"}},
        headers={"Authorization": f"Bearer {b}"},
    )
    a_list = client.get("/v1/decisions", headers={"Authorization": f"Bearer {a}"}).json()
    b_list = client.get("/v1/decisions", headers={"Authorization": f"Bearer {b}"}).json()
    assert [d["title"] for d in a_list] == ["A1"]
    assert [d["title"] for d in b_list] == ["B1"]
