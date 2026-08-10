"""Evidence (atomic sourced fact) — [05 §5.3]. Org-owned, **immutable**.

The ``embedding vector`` column + HNSW index are deferred to the M2 recall
milestone (D-3, ADR-0018); the rest of the schema is intact. Immutability is
enforced by grants (INSERT/SELECT only for the runtime role) in migration 0002.
"""

from __future__ import annotations

import datetime as dt
import uuid
from typing import Any

from sqlalchemy import ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, CreatedAtMixin, UUIDPKMixin


class Evidence(UUIDPKMixin, CreatedAtMixin, Base):
    __tablename__ = "evidence"

    run_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("report_run.id", ondelete="CASCADE"), index=True
    )
    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organization.id", ondelete="CASCADE"))
    source_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("source.id", ondelete="SET NULL"), default=None
    )
    statement: Mapped[str]
    value: Mapped[dict[str, Any] | None] = mapped_column(JSONB, default=None)
    source_tier: Mapped[str | None] = mapped_column(default=None)
    freshness: Mapped[str | None] = mapped_column(default=None)
    observed_at: Mapped[dt.datetime | None] = mapped_column(default=None)
    extraction_certainty: Mapped[str | None] = mapped_column(default=None)
    snapshot_ref: Mapped[str | None] = mapped_column(default=None)
    license: Mapped[str | None] = mapped_column(default=None)
    subject_ref: Mapped[dict[str, Any] | None] = mapped_column(JSONB, default=None)
    supersedes_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("evidence.id", ondelete="SET NULL"), default=None
    )
    # embedding: deferred to M2 (D-3) — no pgvector dependency in M1.1.
