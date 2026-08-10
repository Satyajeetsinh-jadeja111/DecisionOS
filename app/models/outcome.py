"""Outcome (real-world feedback after a recommendation) — [05 §5.3], [07 Part B].

Table only in M1.1; the capture endpoint pairs with completed reports (M1.2+).
"""

from __future__ import annotations

import uuid

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, CreatedAtMixin, UUIDPKMixin


class Outcome(UUIDPKMixin, CreatedAtMixin, Base):
    __tablename__ = "outcome"

    run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("report_run.id", ondelete="CASCADE"))
    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organization.id", ondelete="CASCADE"))
    followed: Mapped[bool | None] = mapped_column(default=None)
    result: Mapped[str | None] = mapped_column(default=None)
    would_repeat: Mapped[bool | None] = mapped_column(default=None)
    notes: Mapped[str | None] = mapped_column(default=None)
