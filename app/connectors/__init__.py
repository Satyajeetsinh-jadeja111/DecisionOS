"""Connector layer: provider-agnostic research sources ([10], ADR-0008).

Connectors return normalized ``ConnectorResult`` material; the Research role turns
that into immutable, attributed evidence. The M1.2 connectors are deterministic
offline stubs; real HTTP connectors (with the SSRF/egress guard) are M3.
"""

from __future__ import annotations

from app.connectors.base import Connector, ConnectorError
from app.connectors.registry import default_connectors
from app.connectors.scheduler import run_connectors
from app.connectors.schemas import ConnectorResult, Finding, SourceMeta

__all__ = [
    "Connector",
    "ConnectorError",
    "ConnectorResult",
    "Finding",
    "SourceMeta",
    "default_connectors",
    "run_connectors",
]
