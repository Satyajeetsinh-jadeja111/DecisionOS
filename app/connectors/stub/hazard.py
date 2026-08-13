"""Stub hazard / flood-exposure connector (T2). Deterministic per address."""

from __future__ import annotations

from typing import Any

from app.connectors.schemas import ConnectorResult, Finding, SourceMeta

SOURCE_KEY = "gov_hazard_flood"


class HazardStub:
    key = "hazard_flood"

    def source(self) -> SourceMeta:
        return SourceMeta(
            key=SOURCE_KEY,
            name="National Hazard & Flood Map (stub)",
            tier="T2",
            license="open-data",
        )

    def capabilities(self) -> tuple[str, ...]:
        return ("hazard_flood",)

    async def fetch(self, subject: dict[str, Any]) -> ConnectorResult:
        address = str(subject.get("address", "the subject property"))
        zone_idx = sum(ord(c) for c in address) % 3
        zone = ("low", "moderate", "high")[zone_idx]
        stance_note = {
            "low": "outside mapped flood zones",
            "moderate": "in a moderate-risk flood fringe",
            "high": "within a high-risk flood zone",
        }[zone]
        return ConnectorResult(
            source=self.source(),
            findings=[
                Finding(
                    checklist_item="hazard_flood",
                    statement=f"{address} is {stance_note} (risk: {zone}).",
                    value={"flood_risk": zone},
                    freshness="fresh",
                    extraction_certainty="medium",
                )
            ],
        )
