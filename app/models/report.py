"""Report (generated, versioned output) — [05 §5.3]. Org-owned."""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, CreatedAtMixin, UUIDPKMixin


class Report(UUIDPKMixin, CreatedAtMixin, Base):
    __tablename__ = "report"

    run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("report_run.id", ondelete="CASCADE"))
    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organization.id", ondelete="CASCADE"))
    version: Mapped[int] = mapped_column(default=1)
    content: Mapped[dict[str, Any] | None] = mapped_column(JSONB, default=None)
    storage_ref: Mapped[str | None] = mapped_column(default=None)
