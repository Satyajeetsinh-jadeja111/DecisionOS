"""Connector registry: which connectors are active for a domain.

Property uses deterministic stubs (M1.2). Business-location uses illustrative stubs by
default, and swaps in real (HTTP, key-gated, SSRF-guarded) connectors for any factor
whose API key is configured — real data replaces the illustrative stub for those
checklist items, and the stubs cover the rest. When real connectors land for property
they register here behind the same ``Connector`` protocol; the pipeline is unchanged.
"""

from __future__ import annotations

from app.connectors.base import Connector
from app.connectors.real import business_real_connectors
from app.connectors.stub import (
    HazardStub,
    OwnershipRegistryStub,
    ValuationStub,
    business_stub_connectors,
)


def _business_connectors() -> list[Connector]:
    # Real connectors that have an API key configured win for their checklist items;
    # illustrative stubs fill every item a configured real connector does not cover.
    real = [c for c in business_real_connectors() if c.configured()]
    covered = {cap for c in real for cap in c.capabilities()}
    stubs = [c for c in business_stub_connectors() if not set(c.capabilities()) <= covered]
    return [*real, *stubs]


def default_connectors(domain_key: str = "property") -> list[Connector]:
    """Return the active connectors for a domain."""
    if domain_key == "property":
        return [OwnershipRegistryStub(), HazardStub(), ValuationStub()]
    if domain_key == "business_location":
        return _business_connectors()
    return []
