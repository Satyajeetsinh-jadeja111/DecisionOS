"""Organization (tenant root) — [05 §5.3]."""

from __future__ import annotations

import datetime as dt

from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPKMixin


class Organization(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "organization"

    name: Mapped[str]
    plan: Mapped[str] = mapped_column(default="free", server_default="free")
    deleted_at: Mapped[dt.datetime | None] = mapped_column(default=None)
