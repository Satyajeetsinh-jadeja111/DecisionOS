"""Provider-agnostic connector contracts ([10 §10.x]).

Connectors return **normalized** source + finding material; provider-specific
shapes never leak into the pipeline. Each ``Finding`` carries provenance
(source, tier, freshness, licence, extraction certainty) so the Research role can
persist immutable, fully-attributed evidence.
"""

from __future__ import annotations

import datetime as dt
from typing import Any

from pydantic import BaseModel, Field


class SourceMeta(BaseModel):
    """Reference metadata for a data source (mirrors the global ``source`` table)."""

    key: str  # stable key; matches a seeded ``source.key`` row
    name: str
    tier: str  # source reliability tier: T1 (authoritative) .. T4 (weak)
    license: str


class Finding(BaseModel):
    """One normalized, attributed fact produced by a connector."""

    checklist_item: str
    statement: str
    value: dict[str, Any] = Field(default_factory=dict)
    freshness: str = "fresh"  # fresh | aging | stale
    observed_at: dt.datetime | None = None
    extraction_certainty: str = "medium"  # high | medium | low


class ConnectorResult(BaseModel):
    """The outcome of one connector fetch (findings + availability signal)."""

    source: SourceMeta
    findings: list[Finding] = Field(default_factory=list)
    unavailable: bool = False  # True if the source could not be reached / failed
    error: str | None = None
