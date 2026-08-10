"""M1.1 decision data model: decision-side tables + RLS + grants + idempotency FK.

Creates the full remaining schema (decision, report_run, source, evidence, claim,
claim_evidence, report, report_share, run_event, outcome). Org-owned tables get
org-RLS; `source` is global reference data (no RLS). `evidence`/`run_event` are
append-only/immutable (INSERT/SELECT only for the runtime role). The deferred
`idempotency_key.run_id -> report_run.id` FK (O-8) is added here. The
`evidence.embedding` vector column + HNSW index are deferred to M2 (D-3, ADR-0018).

Revision ID: 0002_decision_data_model
Revises: 0001_auth_tenancy
Create Date: 2026-08-09
"""

from __future__ import annotations

from collections.abc import Sequence

from alembic import op

from app.core.config import get_settings
from app.models import Base

revision: str = "0002_decision_data_model"
down_revision: str | None = "0001_auth_tenancy"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_ORG_COL = "current_setting('app.current_org', true)::uuid"
# Tenant-owned tables introduced here (incl. the D-2 extensions claim_evidence/run_event).
_ORG_TABLES = (
    "decision",
    "report_run",
    "evidence",
    "claim",
    "claim_evidence",
    "report",
    "report_share",
    "run_event",
    "outcome",
)
_FULL_DML = (
    "decision",
    "report_run",
    "claim",
    "claim_evidence",
    "report",
    "report_share",
    "outcome",
)
_IMMUTABLE = ("evidence", "run_event")  # append-only: INSERT/SELECT only
# Reverse dependency order for downgrade drops.
_DROP_ORDER = (
    "claim_evidence",
    "report_share",
    "run_event",
    "outcome",
    "report",
    "claim",
    "evidence",
    "report_run",
    "decision",
    "source",
)


def upgrade() -> None:
    bind = op.get_bind()
    role = get_settings().db_app_role

    # Create only the new tables (existing M0.2 tables are skipped by checkfirst).
    Base.metadata.create_all(bind, checkfirst=True)

    # Extra indexes from 05 §5.5 not covered by model-level index=True.
    op.execute(
        "CREATE INDEX idx_decision_org ON decision (org_id, created_at DESC) "
        "WHERE deleted_at IS NULL"
    )
    op.execute("CREATE INDEX idx_run_decision ON report_run (decision_id, created_at DESC)")
    op.execute("CREATE INDEX idx_evidence_subject ON evidence USING gin (subject_ref)")

    # Row-Level Security on org-owned tables (identical mechanism to M0.2 / ADR-0015).
    for table in _ORG_TABLES:
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
        op.execute(
            f"CREATE POLICY tenant_isolation ON {table} "
            f"USING (org_id = {_ORG_COL}) WITH CHECK (org_id = {_ORG_COL})"
        )

    # Grants for the non-privileged runtime role (new tables are not covered by the
    # 0001 "ALL TABLES" grant, so grant explicitly here).
    for table in _FULL_DML:
        op.execute(f"GRANT SELECT, INSERT, UPDATE, DELETE ON {table} TO {role}")
    for table in _IMMUTABLE:
        op.execute(f"GRANT SELECT, INSERT ON {table} TO {role}")
    op.execute(f"GRANT SELECT ON source TO {role}")

    # Deferred FK from M0.2 (O-8): idempotency_key.run_id -> report_run.id.
    op.execute(
        "ALTER TABLE idempotency_key ADD CONSTRAINT fk_idempotency_key_run_id_report_run "
        "FOREIGN KEY (run_id) REFERENCES report_run (id) ON DELETE SET NULL"
    )


def downgrade() -> None:
    op.execute(
        "ALTER TABLE idempotency_key DROP CONSTRAINT IF EXISTS fk_idempotency_key_run_id_report_run"
    )
    for table in _ORG_TABLES:
        op.execute(f"DROP POLICY IF EXISTS tenant_isolation ON {table}")
    for table in _DROP_ORDER:
        op.execute(f"DROP TABLE IF EXISTS {table} CASCADE")
