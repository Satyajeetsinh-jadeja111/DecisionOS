"""Run event (time-series of run progress) — [05 §5.3]. Org-owned, **append-only**.

**Blueprint extension (D-2, ADR-0018):** an ``org_id`` column is added (the 05 ER
omitted it) so RLS protects direct queries. Append-only is enforced by grants
(INSERT/SELECT only) in migration 0002.
"""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, CreatedAtMixin, UUIDPKMixin


class RunEvent(UUIDPKMixin, CreatedAtMixin, Base):
    __tablename__ = "run_event"

    run_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("report_run.id", ondelete="CASCADE"), index=True
    )
    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organization.id", ondelete="CASCADE"))
    stage: Mapped[str | None] = mapped_column(default=None)
    level: Mapped[str | None] = mapped_column(default=None)
    payload: Mapped[dict[str, Any] | None] = mapped_column(JSONB, default=None)
