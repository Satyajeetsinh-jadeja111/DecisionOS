"""End-to-end pipeline integration against real PostgreSQL + Redis (fake LLM +
deterministic stub connectors).

These tests run fully async in a single event loop (``httpx.AsyncClient`` over the
ASGI app + awaited ``execute_run``) so the app, the queue, and the pipeline share
one loop — no cross-loop datastore issues.

Exercises the whole product flow: signup → decision → run (async, idempotent) →
pipeline execution (planner→research→reasoning→report) → evidence/claims/report
with provenance → outcome → share → public retrieval → revoke. Plus idempotency,
cancellation, the insufficient-evidence gate, the queue+worker path, SSE, and
cross-tenant isolation.
"""

from __future__ import annotations

import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx
from httpx import ASGITransport

from app.core.enums import VERDICTS
from app.pipeline.runner import execute_run


@asynccontextmanager
async def _api() -> AsyncIterator[httpx.AsyncClient]:
    from app.main import app

    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


async def _signup(ac: httpx.AsyncClient) -> tuple[dict[str, str], uuid.UUID]:
    email = f"o{uuid.uuid4().hex}@example.com"
    resp = await ac.post(
        "/v1/auth/signup", json={"email": email, "password": "password123", "name": "O"}
    )
    headers = {"Authorization": f"Bearer {resp.json()['access_token']}"}
    me = (await ac.get("/v1/me", headers=headers)).json()
    return headers, uuid.UUID(me["org"]["id"])


async def _create_decision(
    ac: httpx.AsyncClient, headers: dict[str, str], address: str = "12 Oak St"
) -> str:
    resp = await ac.post(
        "/v1/decisions",
        json={"title": address, "inputs": {"address": address, "budget": 500000}},
        headers=headers,
    )
    assert resp.status_code == 201
    return resp.json()["id"]


async def test_full_property_flow() -> None:
    async with _api() as ac:
        headers, org_id = await _signup(ac)
        decision_id = await _create_decision(ac, headers)

        created = await ac.post(
            f"/v1/decisions/{decision_id}/runs", json={"depth": "deep"}, headers=headers
        )
        assert created.status_code == 202
        body = created.json()
        run_id = body["run_id"]
        assert body["status"] == "queued"
        assert body["stream_url"].endswith(f"/runs/{run_id}/events")

        # Execute the pipeline (the exact path the worker runs).
        assert await execute_run(uuid.UUID(run_id), org_id) == "complete"

        run = (await ac.get(f"/v1/runs/{run_id}", headers=headers)).json()
        assert run["status"] == "complete"
        assert run["verdict"] in VERDICTS and run["verdict"] != "insufficient_evidence"
        assert run["coverage"]["critical_met"] == run["coverage"]["critical_total"] == 5
        assert run["tokens"] and run["tokens"] > 0
        assert run["report_id"]

        evidence = (await ac.get(f"/v1/runs/{run_id}/evidence", headers=headers)).json()
        assert len(evidence) >= 5
        assert all(e["source_tier"] for e in evidence)  # provenance

        claims = (await ac.get(f"/v1/runs/{run_id}/claims", headers=headers)).json()
        assert claims
        assert all(c["evidence"] for c in claims)  # verdict → claim → evidence → source

        content = (await ac.get(f"/v1/runs/{run_id}/report", headers=headers)).json()["content"]
        for section in ("recommendation", "why", "evidence", "risks", "recommended_next_actions"):
            assert section in content
        assert content["recommendation"]["verdict"] == run["verdict"]
        # M2: deterministic confidence band + epistemic labels are present.
        assert run["confidence_band"] in {"high", "medium", "low", "insufficient"}
        assert "epistemics" in content
        assert all(e.get("kind") in {"fact", "inference"} for e in content["evidence"])
        # M2.2: LLM-authored explanation node — present, honestly sourced, no
        # hallucinated citations. With the fake provider the source is the honest
        # deterministic fallback; every citation must reference a real evidence id.
        assert content["explanation_source"] in {"llm", "deterministic"}
        exp = content["explanation"]
        assert exp and exp["executive_summary"]
        evidence_ids = {e["id"] for e in evidence}
        cited = {
            cid for item in exp["key_findings"] + exp["conflicts"] for cid in item["evidence_ids"]
        }
        assert cited, "the explanation cites at least one piece of evidence"
        assert cited <= evidence_ids, "every citation references real supplied evidence"

        out = await ac.post(
            f"/v1/runs/{run_id}/outcome",
            json={"followed": True, "result": "bought", "would_repeat": True, "notes": "ok"},
            headers=headers,
        )
        assert out.status_code == 200
        assert (await ac.get(f"/v1/runs/{run_id}/outcome", headers=headers)).json()["followed"]

        share = (await ac.post(f"/v1/runs/{run_id}/report/share", json={}, headers=headers)).json()
        token = share["share_token"]
        public = await ac.get(f"/v1/r/{token}")
        assert public.status_code == 200
        assert public.json()["content"]["recommendation"]["verdict"] == run["verdict"]
        assert (
            await ac.delete(f"/v1/report-shares/{share['share_id']}", headers=headers)
        ).status_code == 204
        assert (await ac.get(f"/v1/r/{token}")).status_code == 404


async def test_idempotent_run_creation() -> None:
    async with _api() as ac:
        headers, _ = await _signup(ac)
        decision_id = await _create_decision(ac, headers)
        key = uuid.uuid4().hex
        h = {**headers, "Idempotency-Key": key}

        first = await ac.post(
            f"/v1/decisions/{decision_id}/runs", json={"depth": "deep"}, headers=h
        )
        second = await ac.post(
            f"/v1/decisions/{decision_id}/runs", json={"depth": "deep"}, headers=h
        )
        assert first.status_code == second.status_code == 202
        assert first.json()["run_id"] == second.json()["run_id"]  # replay, not duplicate

        conflict = await ac.post(
            f"/v1/decisions/{decision_id}/runs", json={"depth": "shallow"}, headers=h
        )
        assert conflict.status_code == 409  # same key, different payload


async def test_cancel_prevents_execution() -> None:
    async with _api() as ac:
        headers, org_id = await _signup(ac)
        decision_id = await _create_decision(ac, headers)
        run_id = (
            await ac.post(f"/v1/decisions/{decision_id}/runs", json={}, headers=headers)
        ).json()["run_id"]

        cancelled = await ac.post(f"/v1/runs/{run_id}/cancel", headers=headers)
        assert cancelled.status_code == 200
        assert cancelled.json()["status"] == "cancelled"

        assert await execute_run(uuid.UUID(run_id), org_id) == "cancelled"
        assert (await ac.get(f"/v1/runs/{run_id}", headers=headers)).json()["status"] == "cancelled"
        assert (await ac.get(f"/v1/runs/{run_id}/report", headers=headers)).status_code == 404


async def test_insufficient_evidence_gate(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """A critical item with no source forces verdict=insufficient_evidence (no fabrication)."""
    from app.connectors.stub import HazardStub, ValuationStub
    from app.pipeline import research

    monkeypatch.setattr(research, "default_connectors", lambda _dk: [HazardStub(), ValuationStub()])
    async with _api() as ac:
        headers, org_id = await _signup(ac)
        decision_id = await _create_decision(ac, headers)
        run_id = (
            await ac.post(f"/v1/decisions/{decision_id}/runs", json={}, headers=headers)
        ).json()["run_id"]
        assert await execute_run(uuid.UUID(run_id), org_id) == "complete"

        run = (await ac.get(f"/v1/runs/{run_id}", headers=headers)).json()
        assert run["verdict"] == "insufficient_evidence"
        assert run["coverage"]["critical_met"] < run["coverage"]["critical_total"]


async def test_queue_and_worker_process_one() -> None:
    """The Redis queue + worker.process_one path executes a run end-to-end."""
    from app.services import decision as decision_service
    from app.services import run as run_service
    from app.worker import process_one
    from tests.integration.helpers import seed_org

    org_id, user_id = await seed_org("queueco")
    decision = await decision_service.create_decision(
        org_id=org_id,
        actor_user_id=user_id,
        domain_key="property",
        title="99 Queue Rd",
        inputs={"address": "99 Queue Rd"},
    )
    created = await run_service.create_run(
        org_id=org_id, actor_user_id=user_id, decision_id=decision.id
    )
    assert created.status == "queued"

    assert await process_one(timeout=5) == "complete"  # dequeues + executes
    run, report_id = await run_service.get_run(org_id=org_id, run_id=created.run_id)
    assert run.status == "complete"
    assert report_id is not None


async def test_sse_replays_events_after_completion() -> None:
    async with _api() as ac:
        headers, org_id = await _signup(ac)
        decision_id = await _create_decision(ac, headers)
        run_id = (
            await ac.post(f"/v1/decisions/{decision_id}/runs", json={}, headers=headers)
        ).json()["run_id"]
        assert await execute_run(uuid.UUID(run_id), org_id) == "complete"

        token = (await ac.post(f"/v1/runs/{run_id}/stream-token", headers=headers)).json()[
            "stream_token"
        ]
        seen: list[str] = []
        async with ac.stream("GET", f"/v1/runs/{run_id}/events?stream_token={token}") as resp:
            assert resp.status_code == 200
            async for line in resp.aiter_lines():
                if line.startswith("event:"):
                    seen.append(line.split(":", 1)[1].strip())
                if "complete" in seen:
                    break
        assert "planning" in seen and "complete" in seen  # ordered replay incl. terminal


async def test_run_cross_tenant_isolation() -> None:
    async with _api() as ac:
        headers_a, org_a = await _signup(ac)
        decision_a = await _create_decision(ac, headers_a)
        run_a = (
            await ac.post(f"/v1/decisions/{decision_a}/runs", json={}, headers=headers_a)
        ).json()["run_id"]
        await execute_run(uuid.UUID(run_a), org_a)

        headers_b, _ = await _signup(ac)
        assert (await ac.get(f"/v1/runs/{run_a}", headers=headers_b)).status_code == 404
        assert (await ac.get(f"/v1/runs/{run_a}/report", headers=headers_b)).status_code == 404
        assert (await ac.get(f"/v1/runs/{run_a}/evidence", headers=headers_b)).status_code == 404


async def test_list_runs_for_decision() -> None:
    """GET /decisions/{id}/runs returns the decision's runs, newest first (frontend)."""
    async with _api() as ac:
        headers, _ = await _signup(ac)
        decision_id = await _create_decision(ac, headers)
        assert (await ac.get(f"/v1/decisions/{decision_id}/runs", headers=headers)).json() == []
        run_id = (
            await ac.post(f"/v1/decisions/{decision_id}/runs", json={}, headers=headers)
        ).json()["run_id"]
        listed = (await ac.get(f"/v1/decisions/{decision_id}/runs", headers=headers)).json()
        assert len(listed) == 1
        assert listed[0]["run_id"] == run_id
        assert listed[0]["decision_id"] == decision_id


async def test_billing_status_and_mock_checkout() -> None:
    """GET /billing reports plan + usage; checkout is honest about no provider (M4)."""
    async with _api() as ac:
        headers, _ = await _signup(ac)
        status = (await ac.get("/v1/billing", headers=headers)).json()
        assert status["plan_key"] == "free"
        assert status["token_limit"] == 200_000
        assert status["provider_configured"] is False
        assert any(p["current"] for p in status["plans"])
        # Owner can attempt checkout; the mock never fakes success.
        checkout = await ac.post("/v1/billing/checkout", json={"plan_key": "pro"}, headers=headers)
        assert checkout.status_code == 200
        assert checkout.json()["configured"] is False
        assert checkout.json()["checkout_url"] is None


async def test_tenant_budget_admission_control(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """A fresh run is refused with 402 once the org token budget is exhausted (M3)."""
    from app.core.config import get_settings

    async with _api() as ac:
        headers, org_id = await _signup(ac)
        decision_id = await _create_decision(ac, headers)
        run_id = (
            await ac.post(f"/v1/decisions/{decision_id}/runs", json={}, headers=headers)
        ).json()["run_id"]
        assert await execute_run(uuid.UUID(run_id), org_id) == "complete"  # accrues tokens

        monkeypatch.setenv("DECISIONOS_TENANT_RUN_TOKEN_BUDGET", "1")
        get_settings.cache_clear()
        try:
            resp = await ac.post(f"/v1/decisions/{decision_id}/runs", json={}, headers=headers)
            assert resp.status_code == 402
        finally:
            get_settings.cache_clear()
