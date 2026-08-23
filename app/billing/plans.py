"""Plan catalog (M4). Plans define the cumulative token quota that the run-admission
control enforces. Prices are display-only; nothing here charges money.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Plan:
    key: str
    name: str
    price_usd_month: int | None  # None = "contact us"
    token_limit: int | None  # None = unlimited
    features: tuple[str, ...]


PLANS: dict[str, Plan] = {
    "free": Plan(
        key="free",
        name="Free",
        price_usd_month=0,
        token_limit=200_000,
        features=("1 workspace", "Property decisions", "Evidence + explainable reports"),
    ),
    "pro": Plan(
        key="pro",
        name="Pro",
        price_usd_month=49,
        token_limit=2_000_000,
        features=("Everything in Free", "Priority research", "Report sharing + export"),
    ),
    "team": Plan(
        key="team",
        name="Team",
        price_usd_month=199,
        token_limit=10_000_000,
        features=("Everything in Pro", "Members + roles", "Organization controls"),
    ),
    "enterprise": Plan(
        key="enterprise",
        name="Enterprise",
        price_usd_month=None,
        token_limit=None,
        features=("Everything in Team", "Unlimited usage", "SSO + custom controls"),
    ),
}

DEFAULT_PLAN = "free"


def get_plan(key: str | None) -> Plan:
    """Resolve a plan by key, falling back to Free for unknown/None."""
    return PLANS.get((key or DEFAULT_PLAN).lower(), PLANS[DEFAULT_PLAN])


def token_limit(plan_key: str | None) -> int | None:
    """Cumulative token quota for a plan (None = unlimited)."""
    return get_plan(plan_key).token_limit
