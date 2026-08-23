"""Billing service (M4): org plan + usage status and (mock) checkout/portal.

Reads usage from the store (RLS-scoped), resolves the org's plan, and delegates
checkout/portal to the provider boundary. Quota is enforced elsewhere (run admission);
this service is read + provider orchestration only.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from app.billing import CheckoutResult, get_billing_provider, get_plan
from app.billing.plans import PLANS, Plan
from app.store.repositories import orgs as orgs_repo
from app.store.repositories import runs as runs_repo
from app.store.session import tenant_session


@dataclass
class BillingStatus:
    plan: Plan
    tokens_used: int
    usage_pct: float
    provider: str
    provider_configured: bool


async def get_status(*, org_id: uuid.UUID) -> BillingStatus:
    async with tenant_session(org_id=org_id) as s:
        org = await orgs_repo.get_org(s, org_id)
        used = await runs_repo.total_tokens_for_org(s, org_id)
    plan = get_plan(org.plan if org else None)
    provider = get_billing_provider()
    pct = round(used / plan.token_limit * 100, 1) if plan.token_limit else 0.0
    return BillingStatus(
        plan=plan,
        tokens_used=used,
        usage_pct=min(pct, 100.0),
        provider=provider.name,
        provider_configured=provider.configured,
    )


def all_plans() -> list[Plan]:
    return list(PLANS.values())


async def start_checkout(*, org_id: uuid.UUID, plan_key: str) -> CheckoutResult:
    return get_billing_provider().start_checkout(org_id=str(org_id), plan_key=plan_key)


async def open_portal(*, org_id: uuid.UUID) -> CheckoutResult:
    return get_billing_provider().open_portal(org_id=str(org_id))
