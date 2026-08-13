"""Connector scheduler: run connectors concurrently with per-connector timeout +
bounded retry, degrading a failed source to ``unavailable`` rather than failing the
whole run ([10], ADR-0014 idempotent stages).
"""

from __future__ import annotations

import asyncio
from typing import Any

from app.connectors.base import Connector, ConnectorError
from app.connectors.schemas import ConnectorResult


async def _fetch_one(
    connector: Connector, subject: dict[str, Any], *, timeout: float, retries: int
) -> ConnectorResult:
    last_error: Exception | None = None
    for _ in range(max(1, retries)):
        try:
            return await asyncio.wait_for(connector.fetch(subject), timeout=timeout)
        except asyncio.TimeoutError as exc:  # noqa: UP041  (distinct class on py310 runtime)
            last_error = exc  # transient → retry
        except ConnectorError as exc:
            last_error = exc  # transient → retry
        except Exception as exc:  # defensive: a connector bug must not crash the run
            last_error = exc
            break
    return ConnectorResult(
        source=connector.source(),
        findings=[],
        unavailable=True,
        error=type(last_error).__name__ if last_error else "unknown",
    )


async def run_connectors(
    connectors: list[Connector],
    subject: dict[str, Any],
    *,
    timeout: float = 20.0,
    retries: int = 2,
) -> list[ConnectorResult]:
    """Fetch all connectors concurrently; each result is available or degraded."""
    if not connectors:
        return []
    return await asyncio.gather(
        *(_fetch_one(c, subject, timeout=timeout, retries=retries) for c in connectors)
    )
