"""Deterministic, offline stub connectors for M1.2.

These stand in for real external data sources so the full pipeline is runnable and
testable without network access or credentials. They are the ``fake/mock`` path
described in the task brief; the production connector adapters (real HTTP + egress
allow-list + LLM extraction) arrive in M3. Output is a pure function of the subject
(address), so runs are reproducible.
"""

from __future__ import annotations

from app.connectors.stub.business import (
    CommercialPropertyStub,
    CompetitionStub,
    LocationInsightsStub,
    WorkforceRegulatoryStub,
    business_stub_connectors,
)
from app.connectors.stub.hazard import HazardStub
from app.connectors.stub.ownership import OwnershipRegistryStub
from app.connectors.stub.valuation import ValuationStub

__all__ = [
    "CommercialPropertyStub",
    "CompetitionStub",
    "HazardStub",
    "LocationInsightsStub",
    "OwnershipRegistryStub",
    "ValuationStub",
    "WorkforceRegulatoryStub",
    "business_stub_connectors",
]
