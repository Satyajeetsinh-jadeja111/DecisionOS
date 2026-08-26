"""Widen report_run.verdict CHECK to cover multiple domains' verdict spaces.

The verdict space is per-domain (ADR-0011). The original ``verdict_valid`` constraint
(created via ``create_all`` at 0001, with the property verdict tokens) rejected the
business-location domain's verdicts (``go`` / ``go_with_caution`` / ``not_advised``).
This widens the constraint to the union of all domains' verdict spaces; the
``insufficient_evidence`` sentinel is shared. Idempotent (drop-if-exists then add).

Revision ID: 0005_business_domain_verdicts
Revises: 0004_immutable_grants_fix
Create Date: 2026-08-26
"""

from __future__ import annotations

from collections.abc import Sequence

from alembic import op

from app.core.enums import ALL_VERDICTS, VERDICTS

revision: str = "0005_business_domain_verdicts"
down_revision: str | None = "0004_immutable_grants_fix"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _verdict_check(values: tuple[str, ...]) -> str:
    allowed = ", ".join(f"'{v}'" for v in values)
    return f"verdict is null or verdict in ({allowed})"


def _set_constraint(values: tuple[str, ...]) -> None:
    op.execute("ALTER TABLE report_run DROP CONSTRAINT IF EXISTS verdict_valid")
    op.execute(
        f"ALTER TABLE report_run ADD CONSTRAINT verdict_valid CHECK ({_verdict_check(values)})"
    )


def upgrade() -> None:
    _set_constraint(ALL_VERDICTS)


def downgrade() -> None:
    _set_constraint(VERDICTS)
