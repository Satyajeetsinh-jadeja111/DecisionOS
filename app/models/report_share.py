"""Report share (revocable public link) — [05 §5.3]. Org-owned.

Table only in M1.1; the share endpoints are later (M4). Only the token hash is
stored.
"""

from __future__ import annotations

import datetime as dt
import uuid

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, CreatedAtMixin, UUIDPKMixin


class ReportShare(UUIDPKMixin, CreatedAtMixin, Base):
    __tablename__ = "report_share"

    report_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("report.id", ondelete="CASCADE"))
    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organization.id", ondelete="CASCADE"))
    token_hash: Mapped[str] = mapped_column(index=True)
    expires_at: Mapped[dt.datetime | None] = mapped_column(default=None)
    revoked_at: Mapped[dt.datetime | None] = mapped_column(default=None)
