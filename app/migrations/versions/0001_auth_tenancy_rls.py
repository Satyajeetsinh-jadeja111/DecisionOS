"""M0.2 auth & tenancy schema + RLS + app-role grants.

Revision ID: 0001_auth_tenancy
Revises:
Create Date: 2026-08-08
"""

from __future__ import annotations

import re
from collections.abc import Sequence

from alembic import op

from app.core.config import get_settings
from app.models import Base

_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

revision: str = "0001_auth_tenancy"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Org-owned tables enforce org-RLS. User-scoped auth tables (user, auth_session,
# auth_identity) are intentionally NOT under org-RLS (O-7).
_ORG_OWNED = ("idempotency_key", "audit_log")
_ORG_COL = "current_setting('app.current_org', true)::uuid"
_USER_COL = "current_setting('app.current_user', true)::uuid"
# The token an invited user presents (its hash); lets exactly one invitation be read
# before the user has org context, without weakening org-RLS.
_INVITE_COL = "current_setting('app.invite_token', true)"


def upgrade() -> None:
    bind = op.get_bind()
    settings = get_settings()
    role = settings.db_app_role
    if not _IDENT.match(role):
        raise ValueError(f"Invalid app role identifier: {role!r}")
    password = settings.db_app_password.get_secret_value().replace("'", "''")

    # Create the non-privileged runtime role (LOGIN, NOBYPASSRLS) — ADR-0015, O-6.
    # The password comes from settings/secret store at runtime (not stored in this file).
    op.execute(
        f"DO $$ BEGIN IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname='{role}') THEN "
        f"CREATE ROLE {role} LOGIN NOBYPASSRLS PASSWORD '{password}'; END IF; END $$;"
    )
    op.execute(f"ALTER ROLE {role} WITH LOGIN NOBYPASSRLS")

    # Extensions. citext is required (email column). pgvector is enabled per ADR-0006
    # (no vector columns until M2): created where available (the prod pgvector image),
    # and warn-and-continue where the extension is not installed (e.g. a vanilla dev PG),
    # so the migration is portable. A missing extension surfaces differently across
    # builds — `undefined_file` (58P01) on a source/apt PG, `feature_not_supported`
    # (0A000) on the official postgres:16 image — and a non-superuser hits
    # `insufficient_privilege` (42501); all three are skipped (no vector columns yet).
    op.execute("CREATE EXTENSION IF NOT EXISTS citext")
    op.execute(
        "DO $$ BEGIN "
        "CREATE EXTENSION IF NOT EXISTS vector; "
        "EXCEPTION WHEN undefined_file OR feature_not_supported OR insufficient_privilege THEN "
        "RAISE WARNING 'pgvector unavailable; skipped (no vector columns until M2)'; "
        "END $$;"
    )

    # Tables + their model-defined indexes/constraints.
    Base.metadata.create_all(bind)

    # Composite index from 05 §5.5.
    op.execute("CREATE INDEX idx_audit_org ON audit_log (org_id, created_at DESC)")

    # --- Row-Level Security ---
    # organization: visible only as the active org.
    op.execute("ALTER TABLE organization ENABLE ROW LEVEL SECURITY")
    op.execute(
        f"CREATE POLICY tenant_isolation ON organization "
        f"USING (id = {_ORG_COL}) WITH CHECK (id = {_ORG_COL})"
    )
    # membership: readable within the active org OR by the member themselves
    # (bootstrap); writes must target the active org.
    op.execute("ALTER TABLE membership ENABLE ROW LEVEL SECURITY")
    op.execute(
        f"CREATE POLICY tenant_isolation ON membership "
        f"USING (org_id = {_ORG_COL} OR user_id = {_USER_COL}) "
        f"WITH CHECK (org_id = {_ORG_COL})"
    )
    # invitation: readable within the active org OR by presenting the invite token;
    # writes must target the active org.
    op.execute("ALTER TABLE invitation ENABLE ROW LEVEL SECURITY")
    op.execute(
        f"CREATE POLICY tenant_isolation ON invitation "
        f"USING (org_id = {_ORG_COL} OR token_hash = {_INVITE_COL}) "
        f"WITH CHECK (org_id = {_ORG_COL})"
    )
    # Other org-owned tables: strict org match.
    for table in _ORG_OWNED:
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
        op.execute(
            f"CREATE POLICY tenant_isolation ON {table} "
            f"USING (org_id = {_ORG_COL}) WITH CHECK (org_id = {_ORG_COL})"
        )

    # --- Grants to the non-privileged runtime role ---
    op.execute(f"GRANT USAGE ON SCHEMA public TO {role}")
    op.execute(f"GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO {role}")
    # audit_log is append-only: no UPDATE/DELETE for the runtime role.
    op.execute(f"REVOKE UPDATE, DELETE ON audit_log FROM {role}")


def downgrade() -> None:
    bind = op.get_bind()
    for table in ("organization", "membership", "invitation", *_ORG_OWNED):
        op.execute(f"DROP POLICY IF EXISTS tenant_isolation ON {table}")
        op.execute(f"ALTER TABLE {table} DISABLE ROW LEVEL SECURITY")
    op.execute("DROP INDEX IF EXISTS idx_audit_org")
    Base.metadata.drop_all(bind)
    op.execute("DROP EXTENSION IF EXISTS vector")
    op.execute("DROP EXTENSION IF EXISTS citext")
