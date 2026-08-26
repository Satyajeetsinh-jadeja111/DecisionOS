"""Unit tests for the pipeline building blocks (no DB, no network).

Covers connector normalization + scheduler degradation, planner, reasoning
(claims/coverage/verdict safety gate), report assembly, cost/budget, and the run
state-machine transition table.
"""

from __future__ import annotations

import uuid

from app.connectors import ConnectorResult, run_connectors
from app.connectors.base import ConnectorError
from app.connectors.registry import default_connectors
from app.connectors.stub import HazardStub, OwnershipRegistryStub, ValuationStub
from app.core.enums import RUN_TRANSITIONS, VERDICTS
from app.cost import UsageAccumulator, estimate_cost_usd
from app.domain import get_domain
from app.pipeline import planner, report
from app.pipeline.reasoning import (
    EvidenceView,
    build_claim_specs,
    choose_verdict,
    compute_coverage,
)
from app.store.repositories.runs import can_transition

SUBJECT = {"type": "property", "address": "12 Oak St"}


# ---------------------------------------------------------------- connectors


async def test_ownership_stub_is_deterministic_and_covers_items() -> None:
    stub = OwnershipRegistryStub()
    r1 = await stub.fetch(SUBJECT)
    r2 = await stub.fetch(SUBJECT)
    assert [f.model_dump() for f in r1.findings] == [f.model_dump() for f in r2.findings]
    items = {f.checklist_item for f in r1.findings}
    assert {"ownership_title", "encumbrances_liens", "zoning_legal_use"} <= items
    assert r1.source.tier == "T1"


async def test_stub_connectors_together_cover_all_critical_items() -> None:
    critical = {i.key for i in get_domain("property").checklist if i.critical}
    covered: set[str] = set()
    for c in (OwnershipRegistryStub(), HazardStub(), ValuationStub()):
        result = await c.fetch(SUBJECT)
        covered.update(f.checklist_item for f in result.findings)
    assert critical <= covered  # every critical item has a stub source


async def test_scheduler_degrades_failing_connector_to_unavailable() -> None:
    class _Boom:
        key = "boom"

        def source(self) -> object:
            from app.connectors.schemas import SourceMeta

            return SourceMeta(key="boom", name="boom", tier="T4", license="none")

        def capabilities(self) -> tuple[str, ...]:
            return ("valuation",)

        async def fetch(self, subject: dict[str, object]) -> ConnectorResult:
            raise ConnectorError("kaboom")

    results = await run_connectors([_Boom()], SUBJECT, timeout=1.0, retries=2)
    assert len(results) == 1
    assert results[0].unavailable is True
    assert results[0].findings == []


def test_default_connectors_property_only() -> None:
    assert len(default_connectors("property")) == 3
    assert default_connectors("agriculture") == []


# ---------------------------------------------------------------- planner


def test_planner_builds_plan_from_checklist() -> None:
    plan = planner.build_plan(get_domain("property"))
    assert plan["critical_total"] == 5
    assert len(plan["connectors"]) == 3
    keys = {item["key"] for item in plan["checklist"]}
    assert "valuation" in keys


# ---------------------------------------------------------------- reasoning


def _views(risky_flood: bool = False, missing: set[str] | None = None) -> list[EvidenceView]:
    missing = missing or set()
    data = {
        "ownership_title": {"tenure": "freehold"},
        "encumbrances_liens": {"liens": 0},
        "zoning_legal_use": {"zoning": "residential"},
        "hazard_flood": {"flood_risk": "high" if risky_flood else "low"},
        "valuation": {"estimate_usd": 400000},
    }
    return [
        EvidenceView(id=uuid.uuid4(), checklist_item=k, statement=f"{k} fact", value=v)
        for k, v in data.items()
        if k not in missing
    ]


def test_claims_link_evidence_and_flag_risk() -> None:
    specs = build_claim_specs(_views(risky_flood=True))
    by_item = {s.checklist_item: s for s in specs}
    assert by_item["hazard_flood"].stance == "against"
    assert by_item["hazard_flood"].relation == "contradicts"
    assert by_item["ownership_title"].stance == "for"
    # Every claim references at least one evidence id (provenance).
    assert all(s.evidence_ids for s in specs)


def test_coverage_complete_and_incomplete() -> None:
    critical = {
        "ownership_title",
        "encumbrances_liens",
        "zoning_legal_use",
        "hazard_flood",
        "valuation",
    }
    assert compute_coverage(critical, _views())["complete"] is True
    incomplete = compute_coverage(critical, _views(missing={"valuation"}))
    assert incomplete["complete"] is False
    assert "valuation" in incomplete["missing_items"]


def test_verdict_gate_forces_insufficient_when_uncovered() -> None:
    critical = {
        "ownership_title",
        "encumbrances_liens",
        "zoning_legal_use",
        "hazard_flood",
        "valuation",
    }
    coverage = compute_coverage(critical, _views(missing={"valuation"}))
    specs = build_claim_specs(_views(missing={"valuation"}))
    assert (
        choose_verdict(coverage, specs, "buy", critical, verdicts=VERDICTS)
        == "insufficient_evidence"
    )


def test_verdict_gate_downgrades_buy_when_critical_risk() -> None:
    critical = {
        "ownership_title",
        "encumbrances_liens",
        "zoning_legal_use",
        "hazard_flood",
        "valuation",
    }
    coverage = compute_coverage(critical, _views(risky_flood=True))
    specs = build_claim_specs(_views(risky_flood=True))
    # Model over-optimistically says "buy" → gate downgrades to buy_with_caution.
    assert choose_verdict(coverage, specs, "buy", critical, verdicts=VERDICTS) == "buy_with_caution"


def test_verdict_accepts_model_when_no_critical_risk() -> None:
    critical = {
        "ownership_title",
        "encumbrances_liens",
        "zoning_legal_use",
        "hazard_flood",
        "valuation",
    }
    coverage = compute_coverage(critical, _views())
    specs = build_claim_specs(_views())
    assert choose_verdict(coverage, specs, "buy", critical, verdicts=VERDICTS) == "buy"


# ---------------------------------------------------------------- report


def test_report_content_has_all_sections_and_provenance() -> None:
    claims = [
        {
            "statement": "Title is clear.",
            "checklist_item": "ownership_title",
            "stance": "for",
            "evidence": [
                {
                    "statement": "freehold",
                    "source_tier": "T1",
                    "license": "public-record",
                    "freshness": "fresh",
                }
            ],
        },
        {
            "statement": "High flood risk.",
            "checklist_item": "hazard_flood",
            "stance": "against",
            "evidence": [
                {
                    "statement": "flood high",
                    "source_tier": "T2",
                    "license": "open-data",
                    "freshness": "fresh",
                }
            ],
        },
    ]
    content = report.build_content(
        subject=SUBJECT,
        title="12 Oak St",
        verdict="buy_with_caution",
        rationale="mixed",
        executive_summary="summary",
        coverage={"missing_items": []},
        claims=claims,
    )
    for section in get_domain("property").report_sections:
        assert section in content or section in {"recommendation"}  # recommendation is nested
    assert content["recommendation"]["verdict"] == "buy_with_caution"
    assert content["why"] == ["Title is clear."]
    assert content["risks"] == ["High flood risk."]
    assert content["evidence"][0]["source_tier"] == "T1"  # provenance preserved


# ---------------------------------------------------------------- cost / budget


def test_estimate_cost_known_and_unknown_model() -> None:
    cost = estimate_cost_usd("gemini-2.5-flash", 1000, 1000)
    assert cost > 0
    assert estimate_cost_usd("unknown-model", 1000, 1000) == 0


def test_usage_accumulator_sums() -> None:
    acc = UsageAccumulator()
    acc.add("gemini-2.5-flash", 100, 50)
    acc.add("gemini-2.5-pro", 200, 100)
    assert acc.total_tokens == 450
    assert acc.cost_usd > 0


# ---------------------------------------------------------------- state machine


def test_run_transition_table() -> None:
    assert can_transition("queued", "planning")
    assert can_transition("reporting", "complete")
    assert can_transition("researching", "cancelled")
    assert not can_transition("complete", "planning")  # terminal
    assert not can_transition("queued", "reasoning")  # no skipping
    assert RUN_TRANSITIONS["cancelled"] == frozenset()
