# 6 — Database Design (PostgreSQL)

## 6.1 Conventions
- **UUID (v7)** primary keys (`id`), time-ordered for index locality.
- **Timestamps:** `created_at`, `updated_at` (UTC, `timestamptz`).
- **Soft delete:** `deleted_at timestamptz NULL`; partial indexes exclude soft-deleted rows.
- **Multi-tenancy:** every tenant-owned table has `org_id`; **Row-Level Security (RLS)** enforces isolation.
- **Auditing:** append-only `audit_log`; sensitive tables trigger audit rows.
- **JSONB** for flexible/module-specific payloads; promote hot fields to columns as they stabilize.
- **Evidence is immutable** (versioned via `supersedes_id`).

## 6.2 ER Diagram

```mermaid
erDiagram
    ORGANIZATION ||--o{ MEMBERSHIP : has
    USER ||--o{ MEMBERSHIP : in
    ORGANIZATION ||--o{ PROJECT : owns
    PROJECT ||--o{ DECISION : contains
    DECISION ||--o{ DECISION_RUN : has
    DECISION_RUN ||--o{ EVIDENCE : produces
    DECISION_RUN ||--o{ CLAIM : produces
    DECISION_RUN ||--o| REPORT : generates
    EVIDENCE }o--|| SOURCE : from
    CLAIM ||--o{ CLAIM_EVIDENCE : links
    EVIDENCE ||--o{ CLAIM_EVIDENCE : links
    DECISION_RUN ||--o{ RUN_EVENT : logs
    ORGANIZATION ||--o{ API_KEY : issues
    ORGANIZATION ||--o{ SUBSCRIPTION : has
    SUBSCRIPTION ||--o{ USAGE_EVENT : meters
    ORGANIZATION ||--o{ AUDIT_LOG : records
    MODULE ||--o{ DECISION : typifies

    ORGANIZATION {
      uuid id PK
      text name
      text plan
      timestamptz created_at
      timestamptz deleted_at
    }
    USER {
      uuid id PK
      citext email
      text password_hash
      text name
      bool mfa_enabled
      timestamptz created_at
    }
    MEMBERSHIP {
      uuid id PK
      uuid org_id FK
      uuid user_id FK
      text role
    }
    PROJECT {
      uuid id PK
      uuid org_id FK
      text name
      timestamptz deleted_at
    }
    DECISION {
      uuid id PK
      uuid project_id FK
      uuid org_id FK
      text module_key FK
      text title
      jsonb inputs
      text status
      timestamptz deleted_at
    }
    DECISION_RUN {
      uuid id PK
      uuid decision_id FK
      uuid org_id FK
      text status
      text verdict
      int confidence
      jsonb plan
      numeric cost_usd
      int tokens
      timestamptz started_at
      timestamptz finished_at
    }
    EVIDENCE {
      uuid id PK
      uuid run_id FK
      uuid org_id FK
      uuid source_id FK
      text statement
      jsonb value
      numeric confidence
      text license
      text snapshot_ref
      uuid supersedes_id FK
      timestamptz valid_from
      timestamptz valid_to
      timestamptz observed_at
    }
    SOURCE {
      uuid id PK
      text name
      text tier
      text license
      numeric reliability
    }
    CLAIM {
      uuid id PK
      uuid run_id FK
      uuid org_id FK
      text statement
      numeric confidence
      text contributes_to
    }
    CLAIM_EVIDENCE {
      uuid id PK
      uuid claim_id FK
      uuid evidence_id FK
      text relation
    }
    REPORT {
      uuid id PK
      uuid run_id FK
      uuid org_id FK
      int version
      text storage_ref
      timestamptz created_at
    }
    RUN_EVENT {
      uuid id PK
      uuid run_id FK
      text stage
      text level
      jsonb payload
      timestamptz created_at
    }
    API_KEY {
      uuid id PK
      uuid org_id FK
      text hashed_key
      text scopes
      timestamptz last_used_at
      timestamptz revoked_at
    }
    SUBSCRIPTION {
      uuid id PK
      uuid org_id FK
      text stripe_customer_id
      text plan
      text status
      timestamptz current_period_end
    }
    USAGE_EVENT {
      uuid id PK
      uuid org_id FK
      text kind
      numeric quantity
      timestamptz created_at
    }
    AUDIT_LOG {
      uuid id PK
      uuid org_id FK
      uuid actor_user_id
      text action
      text entity_type
      uuid entity_id
      jsonb before
      jsonb after
      inet ip
      timestamptz created_at
    }
    MODULE {
      text key PK
      text name
      jsonb intake_schema
      jsonb scoring
      bool enabled
    }
```

## 6.3 Table Notes

| Table | Notes |
|-------|-------|
| `organization` | Tenant root. `plan` cached from subscription. |
| `user` | Global identity; can belong to many orgs via `membership`. `citext` email. |
| `membership` | Join with `role` (owner/admin/editor/viewer/billing). Unique `(org_id,user_id)`. |
| `decision` | `inputs` JSONB validated against module `intake_schema`. |
| `decision_run` | Immutable once finished; re-runs create new rows. Cost/token accounting. |
| `evidence` | **Immutable**; corrections via `supersedes_id`. `snapshot_ref` → S3 raw capture. |
| `claim` / `claim_evidence` | `relation` ∈ {supports, contradicts}. |
| `report` | Versioned; artifact in S3, metadata here. |
| `run_event` | Time-series of run progress → powers SSE + timeline. Consider partitioning. |
| `audit_log` | Append-only; never updated/deleted; own retention policy. |
| `usage_event` | Metering feed to billing. |

## 6.4 Indexing Strategy

```sql
-- Tenant-scoped hot paths
CREATE INDEX idx_decision_org_status   ON decision (org_id, status) WHERE deleted_at IS NULL;
CREATE INDEX idx_run_decision_started  ON decision_run (decision_id, started_at DESC);
CREATE INDEX idx_evidence_run          ON evidence (run_id);
CREATE INDEX idx_evidence_org_observed ON evidence (org_id, observed_at DESC);
CREATE INDEX idx_claim_run             ON claim (run_id);
CREATE INDEX idx_claimev_claim         ON claim_evidence (claim_id);
CREATE INDEX idx_runevent_run_created  ON run_event (run_id, created_at);
CREATE INDEX idx_audit_org_created     ON audit_log (org_id, created_at DESC);
CREATE UNIQUE INDEX uq_membership      ON membership (org_id, user_id);

-- JSONB & search
CREATE INDEX idx_decision_inputs_gin   ON decision USING gin (inputs);
-- Vector (pgvector) for memory/semantic recall
CREATE INDEX idx_evidence_embedding    ON evidence USING hnsw (embedding vector_cosine_ops);
```

## 6.5 Row-Level Security (tenant isolation)
```sql
ALTER TABLE decision ENABLE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON decision
  USING (org_id = current_setting('app.current_org')::uuid);
```
The API sets `app.current_org` per request from the authenticated context. Applied to every tenant-owned table.

## 6.6 Soft Delete Pattern
- Writes set `deleted_at = now()`; reads filter `deleted_at IS NULL` (via a base query / SQLAlchemy default filter).
- Hard delete only via a governed **data-deletion job** (GDPR "right to be forgotten") that also purges S3 artifacts and audits the purge. **Never** ad-hoc destructive deletes.

## 6.7 Auditing
- **Trigger-based** audit rows on insert/update/soft-delete of sensitive tables (`decision`, `membership`, `api_key`, `subscription`, `organization`).
- Audit rows are append-only, capture actor, before/after JSONB, IP, and are queryable by admins/enterprise for compliance.

## 6.8 Migrations & Integrity
- **Alembic** for schema migrations; forward-only in prod, reviewed in CI.
- FK constraints everywhere; `ON DELETE RESTRICT` for referenced business data (rely on soft delete).
- Check constraints for enums (`status`, `role`, `verdict`) or Postgres `ENUM` types.
- PITR + logical backups (see [DevOps](09-devops.md)).
