"""Research role — [04 §4.2], ADR-0008.

Runs the active connectors for the subject via the scheduler and returns normalized
``ConnectorResult`` material. With the M1.2 stub connectors this material is already
structured, so the Research role persists it directly as evidence (see the runner);
with real connectors (M3) an LLM extraction step turns raw content into findings.
"""

from __future__ import annotations

from typing import Any

from app.connectors import ConnectorResult, default_connectors, run_connectors


async def gather(
    domain_key: str, subject: dict[str, Any], *, timeout: float = 20.0, retries: int = 2
) -> list[ConnectorResult]:
    connectors = default_connectors(domain_key)
    return await run_connectors(connectors, subject, timeout=timeout, retries=retries)
