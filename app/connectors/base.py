"""Connector protocol + errors ([10], ADR-0008).

A connector fetches from exactly one source and returns a normalized
``ConnectorResult``. Real connectors (M3) add an egress allow-list / SSRF guard
([08 §A.4]) and LLM extraction of raw content; the M1.2 stubs are deterministic
and offline so the pipeline can be tested end-to-end without external services.
"""

from __future__ import annotations

from typing import Any, Protocol

from app.connectors.schemas import ConnectorResult, SourceMeta


class ConnectorError(Exception):
    """A connector failed to produce a result (mapped to an unavailable source)."""


class Connector(Protocol):
    key: str

    def source(self) -> SourceMeta: ...

    def capabilities(self) -> tuple[str, ...]:
        """The checklist item keys this connector can produce findings for."""
        ...

    async def fetch(self, subject: dict[str, Any]) -> ConnectorResult: ...
