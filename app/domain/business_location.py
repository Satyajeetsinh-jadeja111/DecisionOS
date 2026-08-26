"""Business-Location Advisor domain (ADR-0011).

"Should I start *this business* at *this location*?" — reuses the whole engine
(pipeline → connectors → evidence → trust → explanation → verdict → report). Only
the intake, research checklist, verdict space, and report template are domain-specific.

Country-agnostic: the location is a free-text place; connectors localize per subject.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, field_validator

from app.core.enums import BUSINESS_VERDICTS
from app.domain.base import ChecklistItem, DomainConfig


class BusinessLocationIntake(BaseModel):
    """Guided intake for 'Should I start this business here?'."""

    business_type: str  # e.g. "coffee shop", "gym", "pharmacy"
    location: str  # address / area / neighbourhood
    budget: float | None = None  # available capital
    target_customer: str | None = None  # who the business serves
    notes: str | None = None

    @field_validator("business_type", "location")
    @classmethod
    def _required(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("must not be empty")
        return cleaned

    @field_validator("budget")
    @classmethod
    def _budget_positive(cls, value: float | None) -> float | None:
        if value is not None and value <= 0:
            raise ValueError("budget must be positive")
        return value


def _subject(intake: Any) -> dict[str, Any]:
    return {
        "type": "business_location",
        "business_type": intake.business_type,
        "location": intake.location,
        # A generic "address" alias so shared code/connectors that key on it still work.
        "address": intake.location,
    }


# Research checklist — the factors that decide whether the business viable here.
# Critical items must have evidence or the verdict is forced to insufficient_evidence.
_CHECKLIST = (
    ChecklistItem("foot_traffic", "Foot / vehicle traffic", critical=True),
    ChecklistItem("purchasing_power", "Area purchasing power / demographics", critical=True),
    ChecklistItem("competition", "Nearby competition", critical=True),
    ChecklistItem("property_availability", "Available property (rent / sale)", critical=True),
    ChecklistItem("operating_costs", "Rent & operating costs", critical=True),
    ChecklistItem("staffing", "Staffing / labour availability", critical=False),
    ChecklistItem("regulatory", "Zoning / licences / permits", critical=False),
    ChecklistItem("accessibility", "Access / parking / transit", critical=False),
)

_REPORT_SECTIONS = (
    "recommendation",
    "why",
    "why_not",
    "evidence",
    "conflicting_evidence",
    "assumptions",
    "unknowns",
    "risks",
    "recommended_next_actions",
)

BUSINESS_LOCATION = DomainConfig(
    key="business_location",
    intake_model=BusinessLocationIntake,
    subject_builder=_subject,
    checklist=_CHECKLIST,
    verdicts=BUSINESS_VERDICTS,
    report_sections=_REPORT_SECTIONS,
    question="whether to start this business at this location",
)
