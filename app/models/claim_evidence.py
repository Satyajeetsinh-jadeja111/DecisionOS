"""Claim↔Evidence link — [05 §5.3/§5.4]. Org-owned.

**Blueprint extension (D-2, ADR-0018):** an ``org_id`` column is added (the 05 ER
omitted it) so this join table is protected by the same org-RLS as every other
tenant-owned table — RLS cannot cascade through foreign keys.
"""

from __future__ import annotations

import uuid

from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.enums import CLAIM_EVIDENCE_RELATIONS
from app.models.base import Base, CreatedAtMixin, UUIDPKMixin

_RELATION = ", ".join(f"'{v}'" for v in CLAIM_EVIDENCE_RELATIONS)


class ClaimEvidence(UUIDPKMixin, CreatedAtMixin, Base):
    __tablename__ = "claim_evidence"

    claim_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("claim.id", ondelete="CASCADE"), index=True
    )
    evidence_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("evidence.id", ondelete="CASCADE"))
    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organization.id", ondelete="CASCADE"))
    relation: Mapped[str]

    __table_args__ = (
        CheckConstraint(f"relation in ({_RELATION})", name="relation_valid"),
        UniqueConstraint("claim_id", "evidence_id", name="uq_claim_evidence_claim_id"),
    )
