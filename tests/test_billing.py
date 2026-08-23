"""Unit tests for the billing plan catalog + provider boundary (no DB, no network)."""

from __future__ import annotations

from app.billing import (
    DEFAULT_PLAN,
    MockBillingProvider,
    get_billing_provider,
    get_plan,
    token_limit,
)


def test_plan_catalog_and_limits() -> None:
    assert get_plan("free").key == "free"
    assert get_plan("PRO").key == "pro"  # case-insensitive
    assert get_plan("nonsense").key == DEFAULT_PLAN  # unknown -> free
    assert get_plan(None).key == DEFAULT_PLAN
    assert token_limit("free") == 200_000
    assert token_limit("enterprise") is None  # unlimited
    assert token_limit("pro") > token_limit("free")  # type: ignore[operator]


def test_mock_provider_is_honest_about_being_unconfigured() -> None:
    provider = get_billing_provider()
    assert isinstance(provider, MockBillingProvider)
    assert provider.configured is False
    checkout = provider.start_checkout(org_id="x", plan_key="pro")
    assert checkout.configured is False
    assert checkout.checkout_url is None  # never fakes a successful payment
    assert "not configured" in checkout.detail.lower()
