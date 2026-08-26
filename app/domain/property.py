"""Property Intelligence domain configuration ([02 §2.5 F-03], [06 §A.4/A.5])."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, field_validator

from app.core.enums import VERDICTS
from app.domain.base import ChecklistItem, DomainConfig


class PropertyIntake(BaseModel):
    """Guided intake for 'Should I buy this property?' — address required."""

    address: str
    budget: float | None = None
    intended_use: str | None = None
    notes: str | None = None

    @field_validator("address")
    @classmethod
    def _address_required(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("address is required")
        return cleaned

    @field_validator("budget")
    @classmethod
    def _budget_positive(cls, value: float | None) -> float | None:
        if value is not None and value <= 0:
            raise ValueError("budget must be positive")
        return value


def _subject(intake: Any) -> dict[str, Any]:
    return {"type": "property", "address": intake.address}


# Critical checklist items ([06 §A.4]) — drive claim.checklist_item and future Trust coverage.
_CHECKLIST = (
    ChecklistItem("ownership_title", "Ownership / title", critical=True),
    ChecklistItem("encumbrances_liens", "Encumbrances / liens", critical=True),
    ChecklistItem("zoning_legal_use", "Zoning / legal use", critical=True),
    ChecklistItem("hazard_flood", "Hazard / flood exposure", critical=True),
    ChecklistItem("valuation", "Valuation", critical=True),
    ChecklistItem("local_context", "Local context", critical=False),
    ChecklistItem("news_legal_events", "News / legal events", critical=False),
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

PROPERTY = DomainConfig(
    key="property",
    intake_model=PropertyIntake,
    subject_builder=_subject,
    checklist=_CHECKLIST,
    verdicts=VERDICTS,
    report_sections=_REPORT_SECTIONS,
    question="whether to buy this property",
)
