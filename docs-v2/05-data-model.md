# 5 — Data Model (V2 Lean)

## 5.1 One database, three capabilities
**PostgreSQL 16** provides everything V2 needs:
- **Relational** tables for the system of record.
- **JSONB** for flexible/domain-specific payloads (intake inputs, evidence values, checklist coverage).
- **`pgvector`** for semantic recall (find similar prior evidence/properties).

**No graph database, no Neo4j, no AGE.** The schema is deliberately **graph-ready** (see §5.8) so a graph can be added post-PMF without a disruptive migration.

## 5.2 Conventions
- **UUID (v7)** PKs; `created_at` on all rows.
- **`updated_at`** only on genuinely mutable entities (org, user, decision, run-in-progress). **Immutable/event tables do not carry `updated_at` or `deleted_at`.** (Fixes a V1 convention contradiction.)
- **Soft delete** (`deleted_at`) only on user-facing mutable entities (org, project, decision).
- **Evidence is immutable**; corrections create a new row via `supersedes_id`.
- **Multi-tenancy:** every tenant-owned row has `org_id`; **RLS** enforced in `api` *and* `worker`.
- **Confidence is a band enum** (`high|medium|low|insufficient`) — no numeric score column (fixes V1's 0..1 vs 0..100 mismatch).

## 5.3 ER diagram

```mermaid
erDiagram
    ORGANIZATION ||--o{ MEMBERSHIP : has
    USER ||--o{ MEMBERSHIP : in
    USER ||--o{ AUTH_SESSION : owns
    USER ||--o{ AUTH_IDENTITY : links
    ORGANIZATION ||--o{ DECISION : owns
    ORGANIZATION ||--o{ INVITATION : issues
    ORGANIZATION ||--o{ IDEMPOTENCY_KEY : scopes
    DECISION ||--o{ REPORT_RUN : has
    REPORT_RUN ||--o{ EVIDENCE : produces
    REPORT_RUN ||--o{ CLAIM : produces
    REPORT_RUN ||--o| REPORT : generates
    REPORT_RUN ||--o{ RUN_EVENT : logs
    REPORT_RUN ||--o| OUTCOME : receives
    REPORT ||--o{ REPORT_SHARE : shared_by
    CLAIM ||--o{ CLAIM_EVIDENCE : links
    EVIDENCE ||--o{ CLAIM_EVIDENCE : links
    EVIDENCE }o--|| SOURCE : from
    ORGANIZATION ||--o{ USAGE_EVENT : meters
    ORGANIZATION ||--o| SUBSCRIPTION : has
    ORGANIZATION ||--o{ AUDIT_LOG : records

    ORGANIZATION { uuid id PK
      text name
      text plan
      timestamptz created_at
      timestamptz updated_at
      timestamptz deleted_at }
    USER { uuid id PK
      citext email
      text password_hash
      text name
      timestamptz created_at
      timestamptz updated_at }
    AUTH_SESSION { uuid id PK
      uuid user_id FK
      text refresh_token_hash
      uuid rotated_from
      inet ip
      text user_agent
      timestamptz expires_at
      timestamptz revoked_at
      timestamptz created_at }
    AUTH_IDENTITY { uuid id PK
      uuid user_id FK
      text provider
      text provider_subject
      timestamptz created_at }
    MEMBERSHIP { uuid id PK
      uuid org_id FK
      uuid user_id FK
      text role
      timestamptz created_at }
    INVITATION { uuid id PK
      uuid org_id FK
      citext email
      text role
      text token_hash
      timestamptz expires_at
      timestamptz accepted_at }
    DECISION { uuid id PK
      uuid org_id FK
      text domain_key
      text title
      jsonb inputs
      jsonb subject
      text status
      timestamptz created_at
      timestamptz updated_at
      timestamptz deleted_at }
    REPORT_RUN { uuid id PK
      uuid decision_id FK
      uuid org_id FK
      text status
      text stage
      jsonb checkpoint
      text verdict
      text confidence_band
      jsonb trust_signals
      jsonb coverage
      numeric cost_usd
      int tokens
      timestamptz created_at
      timestamptz finished_at }
    EVIDENCE { uuid id PK
      uuid run_id FK
      uuid org_id FK
      uuid source_id FK
      text statement
      jsonb value
      text source_tier
      text freshness
      timestamptz observed_at
      text extraction_certainty
      text snapshot_ref
      text license
      jsonb subject_ref
      vector embedding
      uuid supersedes_id FK
      timestamptz created_at }
    SOURCE { uuid id PK
      text key
      text name
      text tier
      text license
      numeric reliability
      timestamptz created_at }
    CLAIM { uuid id PK
      uuid run_id FK
      uuid org_id FK
      text statement
      text checklist_item
      text stance
      timestamptz created_at }
    CLAIM_EVIDENCE { uuid id PK
      uuid claim_id FK
      uuid evidence_id FK
      text relation }
    REPORT { uuid id PK
      uuid run_id FK
      uuid org_id FK
      int version
      jsonb content
      text storage_ref
      timestamptz created_at }
    REPORT_SHARE { uuid id PK
      uuid report_id FK
      uuid org_id FK
      text token_hash
      timestamptz expires_at
      timestamptz revoked_at
      timestamptz created_at }
    RUN_EVENT { uuid id PK
      uuid run_id FK
      text stage
      text level
      jsonb payload
      timestamptz created_at }
    OUTCOME { uuid id PK
      uuid run_id FK
      uuid org_id FK
      bool followed
      text result
      bool would_repeat
      text notes
      timestamptz created_at }
    SUBSCRIPTION { uuid id PK
      uuid org_id FK
      text stripe_customer_id
      text plan
      text status
      timestamptz current_period_end }
    USAGE_EVENT { uuid id PK
      uuid org_id FK
      text kind
      numeric quantity
      uuid run_id
      timestamptz created_at }
    IDEMPOTENCY_KEY { uuid id PK
      uuid org_id FK
      text key
      text request_hash
      uuid run_id
      timestamptz created_at }
    AUDIT_LOG { uuid id PK
      uuid org_id FK
      uuid actor_user_id
      text action
      text entity_type
      uuid entity_id
      jsonb before
      jsonb after
      inet ip
      timestamptz created_at }
```

## 5.4 Notable tables
| Table | Why it exists |
|-------|---------------|
| `auth_session` | Refresh-token rotation + reuse detection (`rotated_from`, `revoked_at`) — fixes V1's missing session store |
| `auth_identity` | OAuth/SSO links — was missing in V1 |
| `invitation`, `idempotency_key`, `report_share` | Concretely support the API/PRD — all missing in V1 |
| `evidence` | Immutable, tiered, freshness-tagged, **`embedding` column present** (V1 indexed a column that didn't exist), `subject_ref` for reuse |
| `report_run` | Holds `stage`+`checkpoint` (the state-machine, §[03](03-architecture.md)), `confidence_band`, `trust_signals`, `coverage` |
| `outcome` | The feedback loop ([07](07-evaluation-and-outcomes.md)) — absent in V1 |
| `claim`/`claim_evidence` | `stance` ∈ {for, against}; `relation` ∈ {supports, contradicts} |

## 5.5 Indexes (essentials)
```sql
CREATE INDEX idx_decision_org        ON decision (org_id, created_at DESC) WHERE deleted_at IS NULL;
CREATE INDEX idx_run_decision        ON report_run (decision_id, created_at DESC);
CREATE INDEX idx_evidence_run        ON evidence (run_id);
CREATE INDEX idx_evidence_subject    ON evidence USING gin (subject_ref);
CREATE INDEX idx_evidence_embedding  ON evidence USING hnsw (embedding vector_cosine_ops);
CREATE INDEX idx_claimev_claim       ON claim_evidence (claim_id);
CREATE INDEX idx_runevent_run        ON run_event (run_id, created_at);
CREATE UNIQUE INDEX uq_membership    ON membership (org_id, user_id);
CREATE UNIQUE INDEX uq_idem          ON idempotency_key (org_id, key);
CREATE INDEX idx_audit_org           ON audit_log (org_id, created_at DESC);
```

## 5.6 Row-Level Security (enforced in api AND worker)
```sql
ALTER TABLE decision ENABLE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON decision
  USING (org_id = current_setting('app.current_org', true)::uuid);
```
- The app connects as a **non-privileged application role** (never the table owner) so RLS is never bypassed.
- Both `api` (per request) and `worker` (per task, from the run's `org_id`) set `app.current_org` before any query. An automated test proves a worker cannot read/write across tenants. *(Fixes the V1 silent-bypass risk.)*

> **M1.1 extension (ADR-0018, D-2):** `claim_evidence` and `run_event` carry an added `org_id` (FK → organization) — omitted from the ER above — so org-RLS protects direct queries on them (RLS cannot cascade through foreign keys). `source` remains global reference data (no `org_id`, no RLS). The `evidence.embedding` vector column + HNSW index are deferred to M2 (D-3).

## 5.7 Soft delete & audit
- Soft delete on mutable user-facing entities only; a governed GDPR job hard-deletes + purges S3 + writes an audit row.
- `audit_log` is append-only (no update/delete) for sensitive actions (auth, role change, share, billing, deletion).

## 5.8 Graph-ready by design (migration path)
We store relationships **relationally now, graph-later** without redesign:
- Entities have stable **`subject_ref`** identity (e.g. a canonical property id) on evidence/claims.
- Relationships are explicit rows (`claim_evidence`, `evidence.subject_ref`) — a superset of graph edges.
- When cross-decision, multi-hop traversal becomes valuable, a graph is populated **from** these tables as a derived read-model behind a `GraphRepository` interface — the system of record stays in Postgres. No data migration, just a new projection ([17](17-migration-path.md)).

---
### Why / Alternatives / Trade-offs / Migration
- **Why one DB:** operational simplicity; JSONB+pgvector cover flexibility and recall.
- **Alternatives:** graph DB now (V1) — rejected: no early payoff, extra ops, split-store retrieval problem.
- **Trade-offs:** complex multi-hop queries are awkward in SQL — acceptable, we don't need them yet.
- **Migration:** §5.8 — graph is an additive derived projection, not a rewrite.
