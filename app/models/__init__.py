"""SQLAlchemy ORM models (docs-v2/05-data-model.md).

Importing this package registers every model on ``Base.metadata`` so Alembic and
the test harness can see the full schema.
"""

from __future__ import annotations

from app.models.audit_log import AuditLog
from app.models.auth_identity import AuthIdentity
from app.models.auth_session import AuthSession
from app.models.base import Base
from app.models.claim import Claim
from app.models.claim_evidence import ClaimEvidence
from app.models.decision import Decision
from app.models.evidence import Evidence
from app.models.idempotency_key import IdempotencyKey
from app.models.invitation import Invitation
from app.models.membership import Membership
from app.models.organization import Organization
from app.models.outcome import Outcome
from app.models.report import Report
from app.models.report_run import ReportRun
from app.models.report_share import ReportShare
from app.models.run_event import RunEvent
from app.models.source import Source
from app.models.user import User

__all__ = [
    "AuditLog",
    "AuthIdentity",
    "AuthSession",
    "Base",
    "Claim",
    "ClaimEvidence",
    "Decision",
    "Evidence",
    "IdempotencyKey",
    "Invitation",
    "Membership",
    "Organization",
    "Outcome",
    "Report",
    "ReportRun",
    "ReportShare",
    "RunEvent",
    "Source",
    "User",
]
