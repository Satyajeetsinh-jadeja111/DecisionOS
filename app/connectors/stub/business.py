"""Illustrative offline connectors for the business-location domain.

These are DETERMINISTIC PLACEHOLDERS, not real market data. Every finding is a pure
function of the subject (business type + location) so runs are reproducible, and every
value is tagged ``_illustrative: True`` and worded as an estimate. Real evidence comes
from the M3 real connectors (``app/connectors/real``) once API keys are configured;
until then these let the full pipeline run end-to-end and demonstrate the structure.

Never present this output as genuine traffic / demographic / listing data.
"""

from __future__ import annotations

from typing import Any

from app.connectors.schemas import ConnectorResult, Finding, SourceMeta


def _score(subject: dict[str, Any], salt: str) -> int:
    """A stable 0..99 pseudo-metric derived from the subject (deterministic)."""
    seed = f"{subject.get('business_type', '')}|{subject.get('location', '')}|{salt}"
    return sum(ord(c) for c in seed) % 100


def _loc(subject: dict[str, Any]) -> str:
    return str(subject.get("location") or subject.get("address") or "the location")


def _biz(subject: dict[str, Any]) -> str:
    return str(subject.get("business_type") or "the business")


class LocationInsightsStub:
    """Foot/vehicle traffic, area purchasing power, and accessibility (illustrative)."""

    key = "location_insights"

    def source(self) -> SourceMeta:
        return SourceMeta(
            key="location_insights_stub",
            name="Location Insights (illustrative)",
            tier="T3",
            license="illustrative-estimate",
        )

    def capabilities(self) -> tuple[str, ...]:
        return ("foot_traffic", "purchasing_power", "accessibility")

    async def fetch(self, subject: dict[str, Any]) -> ConnectorResult:
        loc, biz = _loc(subject), _biz(subject)
        traffic = _score(subject, "traffic")
        income = _score(subject, "income")
        access = _score(subject, "access")
        return ConnectorResult(
            source=self.source(),
            findings=[
                Finding(
                    checklist_item="foot_traffic",
                    statement=(
                        f"Illustrative estimate: {loc} sees roughly {traffic * 60 + 500} "
                        f"people/day passing — {'low' if traffic < 40 else 'moderate-to-high'} "
                        f"for a {biz}."
                    ),
                    value={
                        "_illustrative": True,
                        "estimated_daily_footfall": traffic * 60 + 500,
                        "_risk": traffic < 40,
                    },
                    freshness="aging",
                    extraction_certainty="low",
                ),
                Finding(
                    checklist_item="purchasing_power",
                    statement=(
                        f"Illustrative estimate: area purchasing power index is {income}/100 "
                        f"({'below' if income < 40 else 'around or above'} average)."
                    ),
                    value={
                        "_illustrative": True,
                        "purchasing_power_index": income,
                        "_risk": income < 40,
                    },
                    freshness="aging",
                    extraction_certainty="low",
                ),
                Finding(
                    checklist_item="accessibility",
                    statement=(
                        f"Illustrative estimate: access/parking/transit score "
                        f"{access}/100 for {loc}."
                    ),
                    value={"_illustrative": True, "accessibility_score": access},
                    freshness="aging",
                    extraction_certainty="low",
                ),
            ],
        )


class CompetitionStub:
    """Nearby competition for the business type (illustrative)."""

    key = "competition"

    def source(self) -> SourceMeta:
        return SourceMeta(
            key="competition_stub",
            name="Competition Scan (illustrative)",
            tier="T3",
            license="illustrative-estimate",
        )

    def capabilities(self) -> tuple[str, ...]:
        return ("competition",)

    async def fetch(self, subject: dict[str, Any]) -> ConnectorResult:
        loc, biz = _loc(subject), _biz(subject)
        rivals = _score(subject, "competition") % 15
        crowded = rivals >= 8
        return ConnectorResult(
            source=self.source(),
            findings=[
                Finding(
                    checklist_item="competition",
                    statement=(
                        f"Illustrative estimate: about {rivals} comparable {biz} businesses "
                        f"within ~1km of {loc} — "
                        f"{'a crowded market' if crowded else 'a workable field'}."
                    ),
                    value={
                        "_illustrative": True,
                        "competitors_nearby": rivals,
                        "_risk": crowded,
                    },
                    freshness="aging",
                    extraction_certainty="low",
                )
            ],
        )


class CommercialPropertyStub:
    """Available commercial property (rent/sale) and operating costs (illustrative)."""

    key = "commercial_property"

    def source(self) -> SourceMeta:
        return SourceMeta(
            key="commercial_property_stub",
            name="Commercial Property Listings (illustrative)",
            tier="T3",
            license="illustrative-estimate",
        )

    def capabilities(self) -> tuple[str, ...]:
        return ("property_availability", "operating_costs")

    async def fetch(self, subject: dict[str, Any]) -> ConnectorResult:
        loc = _loc(subject)
        listings = _score(subject, "listings") % 12
        rent = 800 + _score(subject, "rent") * 40  # per month, illustrative
        none_available = listings == 0
        return ConnectorResult(
            source=self.source(),
            findings=[
                Finding(
                    checklist_item="property_availability",
                    statement=(
                        f"Illustrative estimate: ~{listings} commercial units for rent/sale "
                        f"near {loc}."
                        + ("" if not none_available else " No units currently listed.")
                    ),
                    value={
                        "_illustrative": True,
                        "units_available": listings,
                        "_risk": none_available,
                    },
                    freshness="aging",
                    extraction_certainty="low",
                ),
                Finding(
                    checklist_item="operating_costs",
                    statement=(
                        f"Illustrative estimate: typical unit rent near {loc} is about "
                        f"{rent}/month."
                    ),
                    value={"_illustrative": True, "estimated_rent_per_month": rent},
                    freshness="aging",
                    extraction_certainty="low",
                ),
            ],
        )


class WorkforceRegulatoryStub:
    """Staffing/labour availability and licensing/zoning (illustrative)."""

    key = "workforce_regulatory"

    def source(self) -> SourceMeta:
        return SourceMeta(
            key="workforce_regulatory_stub",
            name="Workforce & Regulatory (illustrative)",
            tier="T3",
            license="illustrative-estimate",
        )

    def capabilities(self) -> tuple[str, ...]:
        return ("staffing", "regulatory")

    async def fetch(self, subject: dict[str, Any]) -> ConnectorResult:
        loc, biz = _loc(subject), _biz(subject)
        labor = _score(subject, "labor")
        return ConnectorResult(
            source=self.source(),
            findings=[
                Finding(
                    checklist_item="staffing",
                    statement=(
                        f"Illustrative estimate: local labour availability index {labor}/100 "
                        f"for {biz} roles near {loc}."
                    ),
                    value={
                        "_illustrative": True,
                        "labour_availability_index": labor,
                        "_risk": labor < 35,
                    },
                    freshness="aging",
                    extraction_certainty="low",
                ),
                Finding(
                    checklist_item="regulatory",
                    statement=(
                        f"Illustrative note: a {biz} typically needs standard trade/zoning "
                        f"permits at {loc}; verify with the local authority."
                    ),
                    value={"_illustrative": True, "permits_required": "standard"},
                    freshness="aging",
                    extraction_certainty="low",
                ),
            ],
        )


def business_stub_connectors() -> list[Any]:
    return [
        LocationInsightsStub(),
        CompetitionStub(),
        CommercialPropertyStub(),
        WorkforceRegulatoryStub(),
    ]
