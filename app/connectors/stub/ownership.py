"""Stub government property-registry connector (T1 authoritative).

Covers ownership/title, encumbrances/liens, and zoning/legal-use. Deterministic:
findings are a pure function of the subject address.
"""

from __future__ import annotations

from typing import Any

from app.connectors.schemas import ConnectorResult, Finding, SourceMeta

SOURCE_KEY = "gov_property_registry"


class OwnershipRegistryStub:
    key = "ownership_registry"

    def source(self) -> SourceMeta:
        return SourceMeta(
            key=SOURCE_KEY,
            name="Government Property Registry (stub)",
            tier="T1",
            license="public-record",
        )

    def capabilities(self) -> tuple[str, ...]:
        return ("ownership_title", "encumbrances_liens", "zoning_legal_use")

    async def fetch(self, subject: dict[str, Any]) -> ConnectorResult:
        address = str(subject.get("address", "the subject property"))
        # Deterministic pseudo-variation from the address (no randomness).
        has_lien = (sum(ord(c) for c in address) % 3) == 0
        lien_phrase = (
            "A registered mortgage lien is recorded"
            if has_lien
            else "No liens or encumbrances are recorded"
        )
        findings = [
            Finding(
                checklist_item="ownership_title",
                statement=(
                    f"Title for {address} is registered to a single freehold owner "
                    "with no pending transfer."
                ),
                value={"tenure": "freehold", "owners": 1, "pending_transfer": False},
                extraction_certainty="high",
            ),
            Finding(
                checklist_item="encumbrances_liens",
                statement=f"{lien_phrase} against {address}.",
                value={"liens": 1 if has_lien else 0, "kind": "mortgage" if has_lien else None},
                extraction_certainty="high",
            ),
            Finding(
                checklist_item="zoning_legal_use",
                statement=f"{address} is zoned for residential use with no active variances.",
                value={"zoning": "residential", "variances": 0},
                extraction_certainty="medium",
            ),
        ]
        return ConnectorResult(source=self.source(), findings=findings)
