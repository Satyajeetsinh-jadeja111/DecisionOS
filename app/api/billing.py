"""Billing endpoints ([11] Billing) — plan + usage status, mock checkout/portal.

Read status is available to any member; checkout/portal require the manage (owner)
role. The provider never fakes a successful payment when unconfigured.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import Principal, rate_limit_api, require_manage
from app.schemas.billing import (
    BillingStatusResponse,
    CheckoutRequest,
    CheckoutResponse,
    PlanInfo,
)
from app.services import billing as billing_service

router = APIRouter(prefix="/billing", tags=["billing"])


@router.get("", response_model=BillingStatusResponse)
async def get_billing(principal: Principal = Depends(rate_limit_api)) -> BillingStatusResponse:
    status = await billing_service.get_status(org_id=principal.org_id)
    plans = [
        PlanInfo(
            key=p.key,
            name=p.name,
            price_usd_month=p.price_usd_month,
            token_limit=p.token_limit,
            features=list(p.features),
            current=p.key == status.plan.key,
        )
        for p in billing_service.all_plans()
    ]
    return BillingStatusResponse(
        plan_key=status.plan.key,
        plan_name=status.plan.name,
        price_usd_month=status.plan.price_usd_month,
        token_limit=status.plan.token_limit,
        tokens_used=status.tokens_used,
        usage_pct=status.usage_pct,
        provider=status.provider,
        provider_configured=status.provider_configured,
        plans=plans,
    )


@router.post("/checkout", response_model=CheckoutResponse)
async def checkout(
    body: CheckoutRequest, principal: Principal = Depends(require_manage)
) -> CheckoutResponse:
    result = await billing_service.start_checkout(org_id=principal.org_id, plan_key=body.plan_key)
    return CheckoutResponse(
        configured=result.configured, checkout_url=result.checkout_url, detail=result.detail
    )


@router.post("/portal", response_model=CheckoutResponse)
async def portal(principal: Principal = Depends(require_manage)) -> CheckoutResponse:
    result = await billing_service.open_portal(org_id=principal.org_id)
    return CheckoutResponse(
        configured=result.configured, checkout_url=result.checkout_url, detail=result.detail
    )
