"""Deterministic end-to-end demo of DecisionOS (``python -m scripts.demo``).

Drives the real product flow in-process against your local PostgreSQL + Redis using
the **deterministic fake LLM provider + stub connectors** (no external credentials
required): signup → org → property decision → run → pipeline execution → verdict →
evidence/claims (with provenance) → report → outcome → public share.

Set ``DECISIONOS_LLM_PROVIDER=gemini`` + ``DECISIONOS_GEMINI_API_KEY=...`` to run the
same flow against the real Gemini API instead (adapter behind the gateway).

Prereqs (see README): migrated DB + Redis reachable via the ``DECISIONOS_*`` env.
"""

from __future__ import annotations

import asyncio
import os
import uuid

import httpx
from httpx import ASGITransport

os.environ.setdefault("DECISIONOS_LLM_PROVIDER", "fake")

from app.main import app
from app.pipeline.runner import execute_run


def _hr(title: str) -> None:
    print(f"\n{'=' * 70}\n{title}\n{'=' * 70}")


async def main() -> None:
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://demo") as ac:
        _hr("1. Sign up (creates user + personal org)")
        email = f"demo_{uuid.uuid4().hex[:8]}@example.com"
        signup = (
            await ac.post(
                "/v1/auth/signup",
                json={"email": email, "password": "password123", "name": "Demo User"},
            )
        ).json()
        headers = {"Authorization": f"Bearer {signup['access_token']}"}
        me = (await ac.get("/v1/me", headers=headers)).json()
        org_id = uuid.UUID(me["org"]["id"])
        print(f"   user={email}  org={org_id}  role={me['role']}")

        _hr("2. Create a property decision")
        decision = (
            await ac.post(
                "/v1/decisions",
                json={
                    "title": "Should I buy 12 Oak St?",
                    "inputs": {"address": "12 Oak St, Springfield", "budget": 500000},
                },
                headers=headers,
            )
        ).json()
        print(f"   decision={decision['id']}  status={decision['status']}")
        print(f"   subject={decision['subject']}")

        _hr("3. Start an analysis run (async)")
        run_id = (
            await ac.post(
                f"/v1/decisions/{decision['id']}/runs",
                json={"depth": "deep"},
                headers={**headers, "Idempotency-Key": uuid.uuid4().hex},
            )
        ).json()["run_id"]
        print(f"   run={run_id}  status=queued  (stream at /v1/runs/{run_id}/events)")

        _hr("4. Execute the pipeline (Planner → Research → Reason+Verify → Report)")
        final = await execute_run(uuid.UUID(run_id), org_id)
        print(f"   pipeline finished: status={final}")

        run = (await ac.get(f"/v1/runs/{run_id}", headers=headers)).json()
        print(
            f"   verdict={run['verdict']}  coverage={run['coverage']['critical_met']}"
            f"/{run['coverage']['critical_total']}  tokens={run['tokens']}  "
            f"cost_usd={run['cost_usd']}"
        )
        print(f"   trust_signals={run['trust_signals']}")

        _hr("5. Evidence (immutable, attributed)")
        for ev in (await ac.get(f"/v1/runs/{run_id}/evidence", headers=headers)).json():
            print(f"   [{ev['source_tier']}] {ev['statement']}")

        _hr("6. Claims → evidence (provenance chain)")
        for c in (await ac.get(f"/v1/runs/{run_id}/claims", headers=headers)).json():
            print(f"   ({c['stance']}) {c['checklist_item']}: {c['statement']}")
            for e in c["evidence"]:
                print(f"        └─ evidence[{e['source_tier']}]: {e['statement']}")

        _hr("7. Report")
        content = (await ac.get(f"/v1/runs/{run_id}/report", headers=headers)).json()["content"]
        print(f"   recommendation: {content['recommendation']}")
        print(f"   executive_summary: {content['executive_summary']}")
        print(f"   next_actions: {content['recommended_next_actions']}")

        _hr("8. Record an outcome")
        await ac.post(
            f"/v1/runs/{run_id}/outcome",
            json={"followed": True, "result": "purchased", "would_repeat": True},
            headers=headers,
        )
        print("   outcome recorded (followed=True)")

        _hr("9. Share the report publicly, then read it unauthenticated")
        share = (await ac.post(f"/v1/runs/{run_id}/report/share", json={}, headers=headers)).json()
        public = (await ac.get(f"/v1/r/{share['share_token']}")).json()
        print(f"   share_url={share['share_url']}")
        print(f"   public verdict={public['content']['recommendation']['verdict']}")

        _hr("Demo complete ✅  (fake provider + stub connectors — fully deterministic)")


if __name__ == "__main__":
    asyncio.run(main())
