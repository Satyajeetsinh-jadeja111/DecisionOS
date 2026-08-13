# Architecture Decision Records (ADRs)

These records capture the **significant, hard-to-reverse decisions** behind the DecisionOS V2 Lean architecture, and *why* each was made. They are the durable rationale a new engineer reads to understand "why is it built this way?"

**Format:** every ADR has *Status · Context · Decision · Alternatives · Consequences · Future Migration*.
**Rule:** after Sprint 0, an architectural change requires a **new ADR** (or a superseding one) via the process in [`../blueprint-freeze.md`](../blueprint-freeze.md). No undocumented architectural changes.

| # | Decision | Status |
|---|----------|--------|
| [0001](0001-modular-monolith.md) | Modular monolith (`api` + `worker`) | Accepted |
| [0002](0002-fastapi.md) | FastAPI as the backend framework | Accepted |
| [0003](0003-nextjs.md) | Next.js + React + TypeScript frontend | Accepted |
| [0004](0004-postgresql.md) | PostgreSQL as the primary datastore | Accepted |
| [0005](0005-jsonb.md) | JSONB for flexible/domain data | Accepted |
| [0006](0006-pgvector.md) | pgvector for semantic recall (no separate vector DB) | Accepted |
| [0007](0007-four-ai-roles.md) | Four AI roles instead of a multi-agent system | Accepted |
| [0008](0008-tool-based-research.md) | Tool/connector-based research (not autonomous agents) | Accepted |
| [0009](0009-llm-gateway.md) | A single LLM/Tool Gateway choke point | Accepted |
| [0010](0010-qualitative-confidence.md) | Qualitative confidence bands (not a numeric score) | Accepted |
| [0011](0011-property-only-mvp.md) | Property-only MVP (no multi-domain, no SDK) | Accepted |
| [0012](0012-docker-compose.md) | Docker Compose for local development | Accepted |
| [0013](0013-redis.md) | Redis for queue, cache, rate limits, SSE | Accepted |
| [0014](0014-orchestration.md) | DB-backed state-machine + Redis queue (not Celery/Temporal) | Accepted |
| [0015](0015-row-level-security.md) | Row-Level Security for tenant isolation | Accepted |
| [0016](0016-gemini-mvp-provider.md) | Google Gemini API as the MVP LLM provider (behind the gateway) | Accepted |
| [0017](0017-auth-tenancy.md) | Authentication & tenancy implementation decisions (M0.2) | Accepted |
| [0018](0018-decision-data-model.md) | Decision data model & Property domain config (M1.1) | Accepted |
| [0019](0019-pipeline-and-gateway.md) | Analysis pipeline, LLM gateway (Gemini), connectors & run orchestration (M1.2) | Accepted |

**Status legend:** Proposed · Accepted · Superseded (by ADR-XXXX) · Deprecated.
