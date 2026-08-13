"""Stub market-valuation connector (T3). Deterministic per address."""

from __future__ import annotations

from typing import Any

from app.connectors.schemas import ConnectorResult, Finding, SourceMeta

SOURCE_KEY = "market_valuation"


class ValuationStub:
    key = "valuation"

    def source(self) -> SourceMeta:
        return SourceMeta(
            key=SOURCE_KEY,
            name="Automated Market Valuation Model (stub)",
            tier="T3",
            license="commercial-estimate",
        )

    def capabilities(self) -> tuple[str, ...]:
        return ("valuation", "local_context")

    async def fetch(self, subject: dict[str, Any]) -> ConnectorResult:
        address = str(subject.get("address", "the subject property"))
        base = 350_000 + (sum(ord(c) for c in address) % 50) * 5_000
        return ConnectorResult(
            source=self.source(),
            findings=[
                Finding(
                    checklist_item="valuation",
                    statement=(
                        f"Estimated market value for {address} is approximately "
                        f"${base:,} (AVM, ±10%)."
                    ),
                    value={"estimate_usd": base, "confidence_pct": 90},
                    freshness="aging",
                    extraction_certainty="low",
                ),
                Finding(
                    checklist_item="local_context",
                    statement=(
                        f"The area around {address} shows stable demand and average time-on-market."
                    ),
                    value={"demand": "stable"},
                    freshness="aging",
                    extraction_certainty="low",
                ),
            ],
        )
