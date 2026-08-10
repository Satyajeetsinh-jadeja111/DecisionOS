"""Claim (a reasoned assertion in a report) — [05 §5.3]. Org-owned."""

from __future__ import annotations

import uuid

from sqlalchemy import CheckConstraint, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.core.enums import CLAIM_STANCES
from app.models.base import Base, CreatedAtMixin, UUIDPKMixin

_STANCE = ", ".join(f"'{v}'" for v in CLAIM_STANCES)


class Claim(UUIDPKMixin, CreatedAtMixin, Base):
    __tablename__ = "claim"

    run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("report_run.id", ondelete="CASCADE"))
    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organization.id", ondelete="CASCADE"))
    statement: Mapped[str]
    checklist_item: Mapped[str | None] = mapped_column(default=None)
    stance: Mapped[str | None] = mapped_column(default=None)

    __table_args__ = (
        CheckConstraint(f"stance is null or stance in ({_STANCE})", name="stance_valid"),
    )
