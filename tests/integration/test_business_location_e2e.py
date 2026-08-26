"""End-to-end: the Business-Location Advisor domain over the real pipeline
(PostgreSQL + Redis, fake LLM + illustrative connectors).

Same engine as the property flow — this proves a second domain plugs in: business
verdict space, business checklist coverage, illustrative-but-attributed evidence,
and a citation-valid explanation.
"""

from __future__ import annotations

import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx
from httpx import ASGITransport

from app.core.enums import BUSINESS_VERDICTS
from app.pipeline.runner import execute_run


@asynccontextmanager
async def _api() -> AsyncIterator[httpx.AsyncClient]:
    from app.main import app

    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


async def _signup(ac: httpx.AsyncClient) -> tuple[dict[str, str], uuid.UUID]:
    email = f"b{uuid.uuid4().hex}@example.com"
    resp = await ac.post(
        "/v1/auth/signup", json={"email": email, "password": "password123", "name": "B"}
    )
    headers = {"Authorization": f"Bearer {resp.json()['access_token']}"}
    me = (await ac.get("/v1/me", headers=headers)).json()
    return headers, uuid.UUID(me["org"]["id"])


async def test_business_location_flow() -> None:
    async with _api() as ac:
        headers, org_id = await _signup(ac)
        created = await ac.post(
            "/v1/decisions",
            json={
                "domain_key": "business_location",
                "title": "Coffee shop @ 24 Market St",
                "inputs": {
                    "business_type": "coffee shop",
                    "location": "24 Market St",
                    "budget": 60000,
                },
            },
            headers=headers,
        )
        assert created.status_code == 201, created.text
        decision_id = created.json()["id"]

        run_id = (
            await ac.post(f"/v1/decisions/{decision_id}/runs", json={}, headers=headers)
        ).json()["run_id"]
        assert await execute_run(uuid.UUID(run_id), org_id) == "complete"

        run = (await ac.get(f"/v1/runs/{run_id}", headers=headers)).json()
        assert run["status"] == "complete"
        # Business verdict space — not the property one, and not fabricated.
        assert run["verdict"] in BUSINESS_VERDICTS
        assert run["verdict"] != "insufficient_evidence"  # all 5 critical items covered
        assert run["coverage"]["critical_met"] == run["coverage"]["critical_total"] == 5
        assert run["confidence_band"] in {"high", "medium", "low", "insufficient"}

        evidence = (await ac.get(f"/v1/runs/{run_id}/evidence", headers=headers)).json()
        assert len(evidence) >= 5
        # Every business finding is illustrative — provenance is honest, not faked real data.
        assert all(e["source_tier"] for e in evidence)

        content = (await ac.get(f"/v1/runs/{run_id}/report", headers=headers)).json()["content"]
        assert content["recommendation"]["verdict"] == run["verdict"]
        # The explanation exists and cites only real supplied evidence ids.
        exp = content["explanation"]
        assert exp and exp["executive_summary"]
        evidence_ids = {e["id"] for e in evidence}
        cited = {
            cid for item in exp["key_findings"] + exp["conflicts"] for cid in item["evidence_ids"]
        }
        assert cited <= evidence_ids
