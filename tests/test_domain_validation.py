"""Property domain intake validation (unit; no DB)."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.domain import get_domain


def test_valid_property_inputs_normalize_and_build_subject() -> None:
    domain = get_domain("property")
    inputs, subject = domain.validate_inputs(
        {"address": "  12 Oak St  ", "budget": 500000, "notes": "corner lot"}
    )
    assert inputs["address"] == "12 Oak St"  # trimmed
    assert inputs["budget"] == 500000
    assert "intended_use" not in inputs  # None excluded
    assert subject == {"type": "property", "address": "12 Oak St"}


def test_missing_address_fails_validation() -> None:
    domain = get_domain("property")
    with pytest.raises(ValidationError):
        domain.validate_inputs({"budget": 100000})


def test_blank_address_fails_validation() -> None:
    domain = get_domain("property")
    with pytest.raises(ValidationError):
        domain.validate_inputs({"address": "   "})


def test_non_positive_budget_fails_validation() -> None:
    domain = get_domain("property")
    with pytest.raises(ValidationError):
        domain.validate_inputs({"address": "1 A St", "budget": -5})


def test_unknown_domain_raises_keyerror() -> None:
    with pytest.raises(KeyError):
        get_domain("agriculture")


def test_property_verdict_space_and_checklist() -> None:
    domain = get_domain("property")
    assert domain.verdicts == ("buy", "buy_with_caution", "do_not_buy", "insufficient_evidence")
    critical = [c.key for c in domain.checklist if c.critical]
    assert "ownership_title" in critical and "valuation" in critical
