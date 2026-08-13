"""Connector registry: which connectors are active for a domain.

M1.2 wires the deterministic property stubs. When real connectors land (M3) they
register here behind the same ``Connector`` protocol; the pipeline is unchanged.
"""

from __future__ import annotations

from app.connectors.base import Connector
from app.connectors.stub import HazardStub, OwnershipRegistryStub, ValuationStub


def default_connectors(domain_key: str = "property") -> list[Connector]:
    """Return the active connectors for a domain (property-only in the MVP)."""
    if domain_key != "property":
        return []
    return [OwnershipRegistryStub(), HazardStub(), ValuationStub()]
