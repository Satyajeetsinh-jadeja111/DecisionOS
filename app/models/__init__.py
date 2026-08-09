"""SQLAlchemy ORM models (docs-v2/05-data-model.md).

Importing this package registers every model on ``Base.metadata`` so Alembic and
the test harness can see the full schema.
"""

from __future__ import annotations

from app.models.audit_log import AuditLog
from app.models.auth_identity import AuthIdentity
from app.models.auth_session import AuthSession
from app.models.base import Base
from app.models.idempotency_key import IdempotencyKey
from app.models.invitation import Invitation
from app.models.membership import Membership
from app.models.organization import Organization
from app.models.user import User

__all__ = [
    "AuditLog",
    "AuthIdentity",
    "AuthSession",
    "Base",
    "IdempotencyKey",
    "Invitation",
    "Membership",
    "Organization",
    "User",
]
