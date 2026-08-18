"""Enforce append-only / read-only at the DB layer for evidence, run_event, source.

Forward fix for a grant leak: migration 0001 grants
``SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public`` to the runtime app
role, and its ``Base.metadata.create_all`` creates the *entire* schema — so the
decision-side tables receive full DML too. Migration 0002's ``GRANT SELECT, INSERT``
on the "immutable" tables (``evidence``, ``run_event``) and ``GRANT SELECT`` on
``source`` are **additive** and never revoke the excess UPDATE/DELETE (contrast
``audit_log``, which 0001 explicitly REVOKEs). The result: the non-privileged app
role could UPDATE/DELETE provenance/evidence rows (breaking append-only) and write
global ``source`` reference data (cross-tenant integrity risk).

This migration REVOKEs the excess so the guarantees are DB-enforced, matching the
append-only ``audit_log`` pattern ([05 §5.3], [08 B.2], ADR-0018). The app never
used these privileges (repositories only INSERT/SELECT), so nothing breaks. Applied
as a forward migration so existing databases are corrected, not only fresh ones.

Revision ID: 0004_immutable_grants_fix
Revises: 0003_pipeline_sources_shares
Create Date: 2026-08-18
"""

from __future__ import annotations

import re
from collections.abc import Sequence

from alembic import op

from app.core.config import get_settings

revision: str = "0004_immutable_grants_fix"
down_revision: str | None = "0003_pipeline_sources_shares"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _role() -> str:
    role = get_settings().db_app_role
    if not _IDENT.match(role):
        raise ValueError(f"Invalid app role identifier: {role!r}")
    return role


def upgrade() -> None:
    role = _role()
    # Append-only tables: keep INSERT + SELECT, drop UPDATE + DELETE.
    op.execute(f"REVOKE UPDATE, DELETE ON evidence FROM {role}")
    op.execute(f"REVOKE UPDATE, DELETE ON run_event FROM {role}")
    # Global reference data: read-only for the runtime role (seeded by ops/migration).
    op.execute(f"REVOKE INSERT, UPDATE, DELETE ON source FROM {role}")


def downgrade() -> None:
    role = _role()
    op.execute(f"GRANT UPDATE, DELETE ON evidence TO {role}")
    op.execute(f"GRANT UPDATE, DELETE ON run_event TO {role}")
    op.execute(f"GRANT INSERT, UPDATE, DELETE ON source TO {role}")
