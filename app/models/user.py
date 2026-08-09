"""User (global identity) — [05 §5.3]. User-scoped (no org_id / no org-RLS)."""

from __future__ import annotations

from sqlalchemy.dialects.postgresql import CITEXT
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPKMixin


class User(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "user"

    email: Mapped[str] = mapped_column(CITEXT, unique=True)
    # Nullable: OAuth-only users have no local password.
    password_hash: Mapped[str | None] = mapped_column(default=None)
    name: Mapped[str]
