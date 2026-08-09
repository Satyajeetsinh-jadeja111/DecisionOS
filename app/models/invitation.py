"""Organization invitation — [05 §5.3], [11 §11.2]. Org-owned (org-RLS)."""

from __future__ import annotations

import datetime as dt
import uuid

from sqlalchemy import CheckConstraint, ForeignKey
from sqlalchemy.dialects.postgresql import CITEXT
from sqlalchemy.orm import Mapped, mapped_column

from app.core.roles import ROLE_VALUES
from app.models.base import Base, CreatedAtMixin, UUIDPKMixin

_ROLE_LIST = ", ".join(f"'{r}'" for r in ROLE_VALUES)


class Invitation(UUIDPKMixin, CreatedAtMixin, Base):
    __tablename__ = "invitation"

    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organization.id", ondelete="CASCADE"))
    email: Mapped[str] = mapped_column(CITEXT)
    role: Mapped[str]
    token_hash: Mapped[str] = mapped_column(index=True)
    expires_at: Mapped[dt.datetime]
    accepted_at: Mapped[dt.datetime | None] = mapped_column(default=None)

    __table_args__ = (CheckConstraint(f"role in ({_ROLE_LIST})", name="role_valid"),)
