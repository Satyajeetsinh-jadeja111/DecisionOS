"""OAuth/OIDC identity link — [05 §5.3/§5.4]. User-scoped (no org-RLS).

Provider-agnostic: ``provider`` (e.g. ``google``) + ``provider_subject`` (the OIDC
``sub``) uniquely identify an external identity. The identity model is not coupled
to any specific provider (O-10, ADR-0017).
"""

from __future__ import annotations

import uuid

from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, CreatedAtMixin, UUIDPKMixin


class AuthIdentity(UUIDPKMixin, CreatedAtMixin, Base):
    __tablename__ = "auth_identity"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"))
    provider: Mapped[str]
    provider_subject: Mapped[str]

    __table_args__ = (
        UniqueConstraint("provider", "provider_subject", name="uq_auth_identity_provider"),
    )
