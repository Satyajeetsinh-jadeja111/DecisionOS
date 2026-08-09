"""Auth session (rotating refresh tokens + reuse detection) — [05 §5.3/§5.4], [08 B.1].

User-scoped (no org_id / no org-RLS). Only the refresh-token *hash* is stored;
``rotated_from`` chains a session to its predecessor so a reused (superseded)
token can revoke the whole family.
"""

from __future__ import annotations

import datetime as dt
import uuid

from sqlalchemy import ForeignKey
from sqlalchemy.dialects.postgresql import INET
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, CreatedAtMixin, UUIDPKMixin


class AuthSession(UUIDPKMixin, CreatedAtMixin, Base):
    __tablename__ = "auth_session"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("user.id", ondelete="CASCADE"), index=True
    )
    refresh_token_hash: Mapped[str] = mapped_column(index=True)
    rotated_from: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("auth_session.id", ondelete="SET NULL"), default=None
    )
    ip: Mapped[str | None] = mapped_column(INET, default=None)
    user_agent: Mapped[str | None] = mapped_column(default=None)
    expires_at: Mapped[dt.datetime]
    revoked_at: Mapped[dt.datetime | None] = mapped_column(default=None)
