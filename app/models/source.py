"""Source (data-source reference metadata) — [05 §5.3].

**Global/reference data: NO org_id, NO tenant RLS** — sources are shared metadata,
not tenant-owned evidence. Populated by ops/connectors (M1.2).
"""

from __future__ import annotations

from decimal import Decimal

from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, CreatedAtMixin, UUIDPKMixin


class Source(UUIDPKMixin, CreatedAtMixin, Base):
    __tablename__ = "source"

    key: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str]
    tier: Mapped[str | None] = mapped_column(default=None)
    license: Mapped[str | None] = mapped_column(default=None)
    reliability: Mapped[Decimal | None] = mapped_column(default=None)
