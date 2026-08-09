"""Idempotency key — [05 §5.3/§5.4]. Org-owned (org-RLS).

Table created now (O-8); ``run_id`` is a nullable UUID **without** a foreign key —
the FK to ``report_run`` is added when that table is introduced in M1.1. The
consuming logic (idempotent run creation) also lands in M1.2, not M0.2.
"""

from __future__ import annotations

import uuid

from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, CreatedAtMixin, UUIDPKMixin


class IdempotencyKey(UUIDPKMixin, CreatedAtMixin, Base):
    __tablename__ = "idempotency_key"

    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organization.id", ondelete="CASCADE"))
    key: Mapped[str]
    request_hash: Mapped[str]
    # No FK yet — report_run arrives in M1.1 (O-8).
    run_id: Mapped[uuid.UUID | None] = mapped_column(default=None)

    __table_args__ = (UniqueConstraint("org_id", "key", name="uq_idempotency_key_org_key"),)
