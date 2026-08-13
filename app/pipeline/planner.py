"""Planner role (deterministic scaffold — [04 §4.2], ADR-0007).

The research plan is a deterministic function of the domain checklist + active
connectors (LLM *tailoring* of the plan is deferred to a later milestone; the
scaffold is authoritative and reproducible). Returns a JSON-serializable plan
stored in ``report_run.checkpoint``.
"""

from __future__ import annotations

from typing import Any

from app.connectors import default_connectors
from app.domain.base import DomainConfig


def build_plan(domain: DomainConfig) -> dict[str, Any]:
    connectors = default_connectors(domain.key)
    covered: set[str] = set()
    for c in connectors:
        covered.update(c.capabilities())
    checklist = [
        {
            "key": item.key,
            "label": item.label,
            "critical": item.critical,
            "has_connector": item.key in covered,
        }
        for item in domain.checklist
    ]
    return {
        "checklist": checklist,
        "connectors": [c.key for c in connectors],
        "critical_total": sum(1 for i in domain.checklist if i.critical),
    }
