"""SQLAlchemy declarative base + shared mixins.

Conventions per [05 §5.2](docs-v2/05-data-model.md): UUIDv7 primary keys,
``created_at`` on every row, ``updated_at`` only on mutable entities. Constraint
naming is standardized so Alembic autogenerate is deterministic.
"""

from __future__ import annotations

import datetime as dt
import uuid

from sqlalchemy import DateTime, MetaData, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from uuid6 import uuid7

NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)
    # Every mapped ``datetime`` is stored as TIMESTAMPTZ (timezone-aware), per 05 §5.2.
    type_annotation_map = {dt.datetime: DateTime(timezone=True)}  # noqa: RUF012 (SQLAlchemy attr)


class UUIDPKMixin:
    """UUIDv7 primary key (time-ordered)."""

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid7)


class CreatedAtMixin:
    """``created_at`` timestamp (server default)."""

    created_at: Mapped[dt.datetime] = mapped_column(server_default=func.now())


class TimestampMixin(CreatedAtMixin):
    """``created_at`` + ``updated_at`` for mutable entities."""

    updated_at: Mapped[dt.datetime] = mapped_column(server_default=func.now(), onupdate=func.now())
