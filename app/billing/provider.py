"""Provider-independent billing boundary (M4).

The application talks only to ``BillingProvider``; a concrete Stripe adapter can be
added later without touching callers. With no credentials configured the
``MockBillingProvider`` is used: it never charges money and reports itself as
**not configured**, so the UI can show an honest development state instead of faking a
successful payment.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from app.core.config import get_settings


@dataclass(frozen=True)
class CheckoutResult:
    configured: bool
    checkout_url: str | None
    detail: str


class BillingProvider(Protocol):
    name: str
    configured: bool

    def start_checkout(self, *, org_id: str, plan_key: str) -> CheckoutResult: ...

    def open_portal(self, *, org_id: str) -> CheckoutResult: ...


class MockBillingProvider:
    """Development provider. No network, no charges. Reports not-configured."""

    name = "mock"
    configured = False

    def start_checkout(self, *, org_id: str, plan_key: str) -> CheckoutResult:
        return CheckoutResult(
            configured=False,
            checkout_url=None,
            detail=(
                "Billing provider is not configured in this environment. "
                "Set DECISIONOS_STRIPE_SECRET_KEY to enable real checkout."
            ),
        )

    def open_portal(self, *, org_id: str) -> CheckoutResult:
        return CheckoutResult(
            configured=False,
            checkout_url=None,
            detail="Billing provider is not configured; no customer portal available.",
        )


def get_billing_provider() -> BillingProvider:
    """Return the configured billing provider.

    A real Stripe adapter would be returned when ``DECISIONOS_STRIPE_SECRET_KEY`` is
    set; until that adapter exists we always use the mock and surface it honestly.
    """
    _ = get_settings().stripe_secret_key  # presence gates the real adapter (future)
    return MockBillingProvider()
