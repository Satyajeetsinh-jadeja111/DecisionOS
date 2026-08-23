"""Billing (M4): plan catalog + provider-independent billing boundary.

Plans drive the tenant token quota enforced by run admission; the provider boundary
(``BillingProvider`` + ``MockBillingProvider``) is Stripe-ready but never fakes a
successful payment when unconfigured.
"""

from __future__ import annotations

from app.billing.plans import DEFAULT_PLAN, PLANS, Plan, get_plan, token_limit
from app.billing.provider import (
    BillingProvider,
    CheckoutResult,
    MockBillingProvider,
    get_billing_provider,
)

__all__ = [
    "DEFAULT_PLAN",
    "PLANS",
    "BillingProvider",
    "CheckoutResult",
    "MockBillingProvider",
    "Plan",
    "get_billing_provider",
    "get_plan",
    "token_limit",
]
