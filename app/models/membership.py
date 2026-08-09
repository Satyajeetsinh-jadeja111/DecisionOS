"""Membership (user↔organization + role) — [05 §5.3], [02 §2.6]."""

from __future__ import annotations

import uuid

from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.roles import ROLE_VALUES
from app.models.base import Base, CreatedAtMixin, UUIDPKMixin

_ROLE_LIST = ", ".join(f"'{r}'" for r in ROLE_VALUES)


class Membership(UUIDPKMixin, CreatedAtMixin, Base):
    __tablename__ = "membership"

    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organization.id", ondelete="CASCADE"))
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"))
    role: Mapped[str]

    __table_args__ = (
        UniqueConstraint("org_id", "user_id", name="uq_membership_org_user"),
        CheckConstraint(f"role in ({_ROLE_LIST})", name="role_valid"),
    )
