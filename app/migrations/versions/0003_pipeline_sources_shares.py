"""M1.2 pipeline support: seed connector sources + token-scoped share RLS.

- Seeds the three global ``source`` reference rows the M1.2 stub connectors attribute
  evidence to (idempotent; ops-owned reference data — the runtime app role has SELECT
  only on ``source``).
- Adds **additive** SELECT-only RLS policies on ``report`` and ``report_share`` so an
  unauthenticated public share reader (session with only ``app.share_token`` set) can
  read exactly the one matching, non-revoked share/report — without weakening the
  existing org tenant-isolation policies and without any privileged role at runtime.

Revision ID: 0003_pipeline_sources_shares
Revises: 0002_decision_data_model
Create Date: 2026-08-13
"""

from __future__ import annotations

from collections.abc import Sequence

from alembic import op

revision: str = "0003_pipeline_sources_shares"
down_revision: str | None = "0002_decision_data_model"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_SHARE_TOKEN = "current_setting('app.share_token', true)"

_SOURCES = (
    ("gov_property_registry", "Government Property Registry (stub)", "T1", "public-record", "0.95"),
    ("gov_hazard_flood", "National Hazard & Flood Map (stub)", "T2", "open-data", "0.85"),
    (
        "market_valuation",
        "Automated Market Valuation Model (stub)",
        "T3",
        "commercial-estimate",
        "0.6",
    ),
)


def upgrade() -> None:
    for key, name, tier, license_, reliability in _SOURCES:
        op.execute(
            "INSERT INTO source (id, key, name, tier, license, reliability) VALUES "
            f"(gen_random_uuid(), '{key}', '{name}', '{tier}', '{license_}', {reliability}) "
            "ON CONFLICT (key) DO NOTHING"
        )

    # Additive, SELECT-only, token-scoped read policies (permissive → OR-combined with
    # the existing org tenant_isolation policy). A session with no org context and a
    # matching app.share_token sees exactly the one shared share/report.
    op.execute(
        "CREATE POLICY share_token_read ON report_share FOR SELECT "
        f"USING (token_hash = {_SHARE_TOKEN} AND revoked_at IS NULL)"
    )
    op.execute(
        "CREATE POLICY share_token_read ON report FOR SELECT USING (EXISTS ("
        "SELECT 1 FROM report_share s WHERE s.report_id = report.id "
        f"AND s.token_hash = {_SHARE_TOKEN} AND s.revoked_at IS NULL))"
    )


def downgrade() -> None:
    op.execute("DROP POLICY IF EXISTS share_token_read ON report")
    op.execute("DROP POLICY IF EXISTS share_token_read ON report_share")
    for key, *_rest in _SOURCES:
        op.execute(f"DELETE FROM source WHERE key = '{key}'")
