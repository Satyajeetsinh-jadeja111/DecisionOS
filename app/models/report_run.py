"""Report run (one execution of the pipeline) — [05 §5.3]. Org-owned.

M1.1 creates the table only; the run state-machine (ADR-0014) and verdict/band
population are M1.2/M2. ``verdict``/``confidence_band`` are nullable until set.
"""

from __future__ import annotations

import datetime as dt
import uuid
from decimal import Decimal
from typing import Any

from sqlalchemy import CheckConstraint, ForeignKey, Numeric
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.enums import ALL_VERDICTS, CONFIDENCE_BANDS, RUN_STATUSES
from app.models.base import Base, CreatedAtMixin, UUIDPKMixin

_STATUS = ", ".join(f"'{v}'" for v in RUN_STATUSES)
# Allow every domain's verdict space (property + business + …); nullable until set.
_VERDICT = ", ".join(f"'{v}'" for v in ALL_VERDICTS)
_BAND = ", ".join(f"'{v}'" for v in CONFIDENCE_BANDS)


class ReportRun(UUIDPKMixin, CreatedAtMixin, Base):
    __tablename__ = "report_run"

    decision_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("decision.id", ondelete="CASCADE"))
    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organization.id", ondelete="CASCADE"))
    status: Mapped[str]
    stage: Mapped[str | None] = mapped_column(default=None)
    checkpoint: Mapped[dict[str, Any] | None] = mapped_column(JSONB, default=None)
    verdict: Mapped[str | None] = mapped_column(default=None)
    confidence_band: Mapped[str | None] = mapped_column(default=None)
    trust_signals: Mapped[dict[str, Any] | None] = mapped_column(JSONB, default=None)
    coverage: Mapped[dict[str, Any] | None] = mapped_column(JSONB, default=None)
    cost_usd: Mapped[Decimal | None] = mapped_column(Numeric(12, 4), default=None)
    tokens: Mapped[int | None] = mapped_column(default=None)
    finished_at: Mapped[dt.datetime | None] = mapped_column(default=None)

    __table_args__ = (
        CheckConstraint(f"status in ({_STATUS})", name="status_valid"),
        CheckConstraint(f"verdict is null or verdict in ({_VERDICT})", name="verdict_valid"),
        CheckConstraint(
            f"confidence_band is null or confidence_band in ({_BAND})", name="band_valid"
        ),
    )
