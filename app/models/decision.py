"""Decision (a user's question about a subject) — [05 §5.3]. Org-owned, soft-delete."""

from __future__ import annotations

import datetime as dt
import uuid
from typing import Any

from sqlalchemy import CheckConstraint, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.enums import DECISION_STATUSES
from app.models.base import Base, TimestampMixin, UUIDPKMixin

_STATUS = ", ".join(f"'{v}'" for v in DECISION_STATUSES)


class Decision(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "decision"

    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organization.id", ondelete="CASCADE"))
    domain_key: Mapped[str]
    title: Mapped[str]
    inputs: Mapped[dict[str, Any]] = mapped_column(JSONB)
    subject: Mapped[dict[str, Any]] = mapped_column(JSONB)
    status: Mapped[str]
    deleted_at: Mapped[dt.datetime | None] = mapped_column(default=None)

    __table_args__ = (CheckConstraint(f"status in ({_STATUS})", name="status_valid"),)
