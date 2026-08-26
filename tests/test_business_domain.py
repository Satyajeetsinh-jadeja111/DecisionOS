"""Business-location domain: intake, illustrative connectors, domain-aware reasoning,
and the real-connector scaffold. No DB / no network."""

from __future__ import annotations

import uuid

import pytest
from pydantic import ValidationError

from app.connectors import default_connectors
from app.connectors.real import business_real_connectors
from app.core.enums import BUSINESS_VERDICTS
from app.domain import get_domain
from app.pipeline import reasoning


def test_intake_validation() -> None:
    domain = get_domain("business_location")
    inputs, subject = domain.validate_inputs(
        {"business_type": "coffee shop", "location": "12 Main St", "budget": 50000}
    )
    assert inputs["business_type"] == "coffee shop"
    assert subject["type"] == "business_location"
    assert subject["address"] == "12 Main St"  # generic alias for shared code
    with pytest.raises(ValidationError):
        domain.validate_inputs({"business_type": "  ", "location": "x"})
    with pytest.raises(ValidationError):
        domain.validate_inputs({"business_type": "gym", "location": "x", "budget": -1})


async def test_stub_connectors_cover_every_critical_item() -> None:
    domain = get_domain("business_location")
    critical = {i.key for i in domain.checklist if i.critical}
    subject = {"business_type": "bakery", "location": "5 Market Rd"}
    connectors = default_connectors("business_location")
    covered: set[str] = set()
    for c in connectors:
        result = await c.fetch(subject)
        for f in result.findings:
            covered.add(f.checklist_item)
            assert f.value.get("_illustrative") is True  # never presented as real data
    assert critical <= covered, f"uncovered critical items: {critical - covered}"


async def test_stub_output_is_deterministic() -> None:
    subject = {"business_type": "gym", "location": "9 Hill Ave"}
    [c] = [c for c in default_connectors("business_location") if c.key == "competition"]
    first = await c.fetch(subject)
    second = await c.fetch(subject)
    assert first.model_dump() == second.model_dump()


def test_reasoning_uses_business_verdict_space() -> None:
    coverage = {"complete": True, "critical_met": 5, "critical_total": 5}
    specs: list[reasoning.ClaimSpec] = []
    # A model verdict outside the domain space falls back to the caution verdict.
    v = reasoning.choose_verdict(
        coverage, specs, "buy_with_caution", set(), verdicts=BUSINESS_VERDICTS
    )
    assert v == "go_with_caution"
    # A valid positive verdict is kept when nothing critical is against.
    v = reasoning.choose_verdict(coverage, specs, "go", set(), verdicts=BUSINESS_VERDICTS)
    assert v == "go"


def test_against_critical_blocks_top_verdict() -> None:
    coverage = {"complete": True, "critical_met": 5, "critical_total": 5}
    specs = [
        reasoning.ClaimSpec(
            statement="crowded",
            checklist_item="competition",
            stance="against",
            relation="contradicts",
            evidence_ids=[uuid.uuid4()],
        )
    ]
    v = reasoning.choose_verdict(coverage, specs, "go", {"competition"}, verdicts=BUSINESS_VERDICTS)
    assert v == "go_with_caution"  # cannot return the top verdict against a critical risk


def test_incomplete_coverage_forces_insufficient() -> None:
    coverage = {"complete": False, "critical_met": 3, "critical_total": 5}
    v = reasoning.choose_verdict(coverage, [], "go", set(), verdicts=BUSINESS_VERDICTS)
    assert v == "insufficient_evidence"


def test_generic_risk_flag_drives_stance() -> None:
    views = [
        reasoning.EvidenceView(
            id=uuid.uuid4(),
            checklist_item="foot_traffic",
            statement="low footfall",
            value={"_risk": True},
        )
    ]
    specs = reasoning.build_claim_specs(views)
    assert specs[0].stance == "against"


def test_verdict_prompt_reflects_domain() -> None:
    domain = get_domain("business_location")
    prompt = reasoning.build_verdict_prompt(
        {"location": "42 Elm St"},
        [],
        {"critical_met": 5, "critical_total": 5},
        verdicts=domain.verdicts,
        question=domain.question,
    )
    assert "start this business at this location" in prompt
    assert "go_with_caution" in prompt
    assert "42 Elm St" in prompt


def test_real_connectors_are_unconfigured_by_default() -> None:
    # No API keys set → real connectors report not-configured, so the registry uses
    # only the illustrative stubs (nothing faked as real).
    assert all(not c.configured() for c in business_real_connectors())
    keys = {c.key for c in default_connectors("business_location")}
    assert keys == {
        "location_insights",
        "competition",
        "commercial_property",
        "workforce_regulatory",
    }


async def test_unconfigured_real_connector_fetch_raises() -> None:
    from app.connectors.base import ConnectorError

    [places] = [c for c in business_real_connectors() if c.key == "places"]
    with pytest.raises(ConnectorError):
        await places.fetch({"business_type": "cafe", "location": "x"})
