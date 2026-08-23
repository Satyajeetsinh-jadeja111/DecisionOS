"""Billing request/response schemas ([11] Billing)."""

from __future__ import annotations

from pydantic import BaseModel


class PlanInfo(BaseModel):
    key: str
    name: str
    price_usd_month: int | None
    token_limit: int | None
    features: list[str]
    current: bool = False


class BillingStatusResponse(BaseModel):
    plan_key: str
    plan_name: str
    price_usd_month: int | None
    token_limit: int | None
    tokens_used: int
    usage_pct: float
    provider: str
    provider_configured: bool
    plans: list[PlanInfo]


class CheckoutRequest(BaseModel):
    plan_key: str = "pro"


class CheckoutResponse(BaseModel):
    configured: bool
    checkout_url: str | None
    detail: str
