# ADR-0018 — Decision Data Model & Property Domain Config (M1.1)

- **Status:** Accepted · **Date:** 2026-08-09 · **Complements:** [ADR-0004/0005/0006](0004-postgresql.md) (Postgres/JSONB/pgvector), [ADR-0011](0011-property-only-mvp.md) (Property-only), [ADR-0015](0015-row-level-security.md) (RLS), [ADR-0017](0017-auth-tenancy.md)

## Context
M1.1 implements the Property domain configuration and the decision-side data model ([14-roadmap §14.3 M1.1](../14-roadmap.md), [05](../05-data-model.md)). Several points required decisions before implementation; this ADR records them (approved as D-1…D-5) so nothing changed silently ([blueprint-freeze §8](../blueprint-freeze.md)).

## Decisions
1. **D-1 — No `property` table.** The blueprint models the subject as `decision.subject` JSONB + `evidence.subject_ref` JSONB, validated by a code-level Property **`DomainConfig`** ([03 §3.5](../03-architecture.md), ADR-0011). We do **not** introduce a normalized `property` entity. A normalized/graph representation remains a post-PMF option via the stable `subject_ref` identity ([05 §5.8](../05-data-model.md)).
2. **D-2 — `org_id` added to `claim_evidence` and `run_event` (blueprint extension).** The [05](../05-data-model.md) ER omitted `org_id` on these two tables, but RLS cannot cascade through foreign keys — a direct query would leak across tenants. To honor "RLS on every tenant table" ([ADR-0015](0015-row-level-security.md), [08 B.2](../08-safety-and-security.md)) we add `org_id` (FK → organization, RLS policy, index, grants) to both. This is the only divergence from 05's columns and is recorded here; a note is added to 05.
3. **D-3 — `evidence.embedding` (vector) + HNSW index deferred to M2.** pgvector semantic recall is an M2 feature ([07](../07-evaluation-and-outcomes.md)) and pgvector is not required for M1.1. The `evidence` table is created without the vector column/index now; the extension is still enabled by migration 0001 (tolerantly). The rest of `evidence` matches 05.
4. **D-4 — CHECK constraints for documented enums:** `decision.status`, `report_run.status`, `report_run.verdict` (nullable), `report_run.confidence_band` (nullable), `claim.stance`, `claim_evidence.relation`. Values come from [11](../11-api-spec.md)/[06](../06-trust-and-explainability.md) (see `app/core/enums.py`). Note: the `verdict` CHECK uses the MVP (property) verdict set; multi-domain verdicts would revisit it.
5. **D-5 — Decision creation status.** A successfully validated Property decision is created with `status='ready'`. Invalid intake raises a 422 (pydantic `ValidationError` → problem+json) and is **never persisted**.

## Scope (M1.1)
Migration 0002 creates the **full remaining decision-side schema** (decision, report_run, source, evidence, claim, claim_evidence, report, report_share, run_event, outcome), RLS + grants + indexes, and the deferred `idempotency_key.run_id → report_run.id` FK (O-8). **Only** Property domain validation + `decision` CRUD are implemented. Run execution, pipeline, evidence extraction, claims/report generation, report sharing, outcomes, connectors, and AI/Gemini are **not** in M1.1 (M1.2+). `source` is global reference data (no `org_id`, no RLS). `evidence`/`run_event` are append-only (INSERT/SELECT grants only).

## Alternatives
- Add a `property` table now — rejected (D-1): premature normalization; blueprint uses JSONB subject.
- Leave `claim_evidence`/`run_event` without `org_id` and rely on join-time scoping — rejected (D-2): fragile, not DB-enforced, leak risk.
- Keep the `vector` column now — rejected (D-3): forces pgvector everywhere for an unused-until-M2 feature.

## Consequences
- ✅ Every tenant-owned decision table is RLS-protected and proven by negative isolation tests (API + store).
- ✅ Property intake validation is centralized in the domain config; invalid inputs never persist.
- ✅ Reuses the M0.2 `tenant_session` + GUC mechanism (no second tenant-context mechanism).
- ⚠️ D-2 diverges from 05's columns (documented here + in 05); D-3 means an evidence-embedding migration is still owed at M2; the `verdict` CHECK is MVP/property-specific.

## Future Migration
M1.2 adds the pipeline that writes report_run/evidence/claim/report + run execution; M2 adds `evidence.embedding` + HNSW (recall) and Trust-band computation. All build on this schema without redesign ([17](../17-migration-path.md)).
