# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> **Note:** the project is in the **design / pre-implementation** phase. Until
> the first application release, entries track **architecture and documentation**
> milestones. The architecture version is tracked separately in
> [docs-v2/blueprint-freeze.md](docs-v2/blueprint-freeze.md).

## [Unreleased]

### Added
- **Business-Location Advisor — a second decision domain.** "Should I start *this
  business* at *this location*?" plugs into the existing engine (pipeline → connectors
  → evidence → trust → explanation → verdict → report). New `business_location`
  `DomainConfig` with an 8-item research checklist (foot/vehicle traffic, area
  purchasing power, competition, available property for rent/sale, rent & operating
  costs, staffing, zoning/licences, accessibility) and its own verdict space
  (`go` / `go_with_caution` / `not_advised`). The Reasoning role is now **domain-aware**
  (verdict space + question), risk detection generalized via a `_risk` flag, and the DB
  `verdict` CHECK constraint widened (migration 0005, reversible). Ships **illustrative,
  clearly-labelled** offline connectors (deterministic placeholders — never presented as
  real data) plus a **real-connector scaffold** (`app/connectors/real`, SSRF/egress-
  guarded, API-key-gated: Places/Maps, demographics, listings) that degrades to the
  stubs until keys are configured. Frontend: the create-decision wizard offers both
  domains and business verdict labels. Adds unit + E2E tests; the whole flow is verified
  end-to-end in the running stack.
- **M2.2 — schema-validated Gemini explainability (completes the intelligence loop).**
  A new `app/explain` layer turns the deterministic verdict + supplied evidence into an
  **LLM-authored explanation** with a strict Pydantic schema, **citation validation**
  (every cited id must exist — hallucinated citations are rejected), a bounded prompt
  context with the safety trust-boundary around retrieved evidence, and a
  **repair-once-then-deterministic-fallback** contract (invalid model output is never
  accepted and never blocks the run). The Trust engine stays authoritative over the
  verdict/band; the report now carries the explanation and an **honest**
  `explanation_source` (`llm` vs `deterministic`). The editorial report view renders it
  with a provenance badge and per-finding evidence citations. With the fake provider the
  explanation is the deterministic fallback (reported as such). Adds `tests/test_explain.py`
  (8 units) and E2E citation-validity assertions. (See
  [development-log.md](docs-v2/development-log.md).)
- **M4 billing + product surfaces.** Provider-independent billing boundary
  (`app/billing`) with a Free/Pro/Team/Enterprise plan catalog + token quotas and a
  mock provider that never fakes payments; **plan-based run admission (402)**; a
  `GET /billing` usage API; a **Billing & usage** page; **member invitations** in
  Settings; and **PDF-via-print** for the editorial report. Stripe integration is the
  abstraction + mock only (no charges) until credentials are configured.
- **M2/M3 trust + safety increment.** Deterministic confidence bands + FACT/INFERENCE/
  UNKNOWN/CONFLICT epistemics; a real evaluation gate; SSRF guard; prompt-injection
  trust boundary; tenant token budgets. (See [milestone-plans.md](docs-v2/milestone-plans.md).)
- **Frontend — Property Intelligence web app (`apps/web`).** A real Next.js 14
  (App Router) + strict-TypeScript + Tailwind frontend wired to the live API,
  replacing the placeholder shell: marketing landing, auth, dashboard, a
  create-decision wizard, the decision workspace (overview / evidence / claims /
  report) with **live SSE run progress**, verdict + provenance, an editorial report,
  public report sharing, and outcome capture. Dark/light design system, an SVG/CSS
  "Decision Core", ⌘K command palette, RBAC-aware UI, and full loading/empty/error
  states — with no fabricated data. Adds read-only `GET /decisions/{id}/runs` to the
  backend (with a regression test) purely to support the UI. See
  [`apps/web/README.md`](apps/web/README.md).
- **M1.2 — Analysis pipeline, LLM gateway (Gemini), connectors & run orchestration
  ([ADR-0019](docs-v2/adr/0019-pipeline-and-gateway.md)).** The MVP is now runnable
  end-to-end: the four-role pipeline (Planner → Research → Reason+Verify → Report)
  driven by a DB-backed, crash-safe/resumable run state machine + Redis queue worker;
  the provider-agnostic LLM gateway with a real Google Gemini adapter (SDK confined to
  `app/llm_gateway`, import-linter enforced) plus a deterministic fake provider for
  tests; three deterministic stub connectors + scheduler; immutable, attributed
  evidence; deterministic claims with full provenance (verdict → claim → evidence →
  source) and an insufficient-evidence safety gate; a basic report; idempotent run
  creation; SSE progress streaming; revocable public report sharing (token-scoped
  RLS); outcome capture; and per-run token/cost accounting + budget. New run/report/
  share/outcome API endpoints ([11](docs-v2/11-api-spec.md)), migration 0003, a
  deterministic `scripts/demo.py`, and unit + integration/E2E tests.
- Professional repository governance: `LICENSE` (MIT), `README.md`,
  `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `.editorconfig`,
  `.gitattributes`, and a comprehensive `.gitignore`.

### Changed
- Aligned the repository to the frozen **V2 Lean** architecture and removed all
  references to the obsolete V1 layout:
  - Rewrote `project.md` to be V2-authoritative (V1 referenced only as
    superseded history; no longer instructs building the V1 layout).
  - Updated `Makefile` to the V2 monolith layout (root-level Python commands,
    `api`/`worker` services) — removed `services/api` paths.
  - Updated `.env.example` config path reference to `app/core/config.py`.
  - Marked the V1 blueprint (`docs/`) as a **superseded, non-authoritative
    archive** with a prominent banner in `docs/00-README.md`; retained for
    historical/migration reference only (V2 docs continue to cite it).

### Removed
- Empty V1 scaffold directories: `services/`, `packages/`, `modules/`,
  `infra/docker/`, `infra/k8s/`, `apps/web/app/`, `docs/adr/` (untracked; cleaned
  from the working tree). `infra/k8s` also contradicted V2 (no Kubernetes for MVP).

### Added — M0.1 Repository Foundation
- `app/` Python monolith with two runtimes (`api` = `app.main:app`, `worker` =
  `app.worker`); typed settings, structured JSON logging (`request_id`/`run_id`),
  RFC-9457 error handling, request-id middleware.
- Honest connectivity-only health endpoints: `/v1/health/live`, `/v1/health/ready`
  (Postgres `SELECT 1` + Redis `PING`).
- `Dockerfile` (one image, two entrypoints), `docker-compose.yml` (api/worker/web/
  db-pgvector/redis/minio), `.dockerignore`.
- CI (GitHub Actions): lint → mypy → tests → eval-gate → security scan → build;
  deploy job disabled pending OQ-4. Pre-commit hooks + import-linter boundaries.
- Next.js + TypeScript + Tailwind frontend shell (`apps/web`), with committed
  `package-lock.json`; backend test suite; eval-gate placeholder.
- Development log entry appended for M0.1 (docs-v2/development-log.md).

### Changed — LLM provider decision (Gemini)
- Resolved OQ-2: **Google Gemini API** is the MVP LLM provider (hosted external
  API — **not** local AI), accessed only through the provider-agnostic
  `app/llm_gateway` boundary. Added [ADR-0016](docs-v2/adr/0016-gemini-mvp-provider.md);
  ADR-0009 remains valid (not superseded).
- Removed "self-hosted/local model" PII language from the safety and
  cost-governance docs; PII handling is now minimization/redaction **before** the
  Gemini call, plus provider retention/DPA and egress controls.
- Added provider configuration names (no client, no SDK, no API calls):
  `DECISIONOS_LLM_PROVIDER`, `DECISIONOS_GEMINI_API_KEY` (secret, blank),
  `DECISIONOS_GEMINI_MODEL`, `DECISIONOS_GEMINI_MODEL_REASONING` — in
  `app/core/config.py` and `.env.example`. Gemini adapter deferred to M1.2.

### Added — M0.2 Auth & Tenancy
- PostgreSQL schema (8 tables) via Alembic with UUIDv7, timestamptz, RLS, and a
  non-privileged runtime DB role; `citext` + pgvector extensions.
- Argon2id passwords; JWT access + rotating refresh with reuse detection (family
  revocation); signup/login/logout; HttpOnly refresh cookie + CSRF.
- Google OAuth/OIDC behind a provider-agnostic boundary (Authlib) + callback.
- Organizations/memberships; Owner/Member/Viewer RBAC (server-side); invite/accept.
- Tenant context + PostgreSQL RLS enforced in **api and worker**; negative
  cross-tenant isolation test (API + store + worker).
- Redis rate limiting (429 + Retry-After); audit logging; security headers + CORS;
  readiness integration test (real PostgreSQL + Redis).
- ADR-0017 (auth & tenancy decisions); CI runs Alembic + integration tests on
  Postgres/Redis service containers. No AI/Gemini code (M1.2).

### Added — M1.1 Property Domain Config & Decision Data Model
- `app/domain` Property `DomainConfig` (intake validation, research checklist,
  verdict space, report sections) + `get_domain` registry.
- Migration 0002: full decision-side schema (decision, report_run, source,
  evidence, claim, claim_evidence, report, report_share, run_event, outcome) with
  UUIDv7, timestamptz, JSONB, indexes, CHECK constraints, org-RLS on all
  tenant-owned tables, append-only evidence/run_event, and the deferred
  `idempotency_key.run_id → report_run.id` FK.
- Decision CRUD (create validated→`ready`, invalid→422 not persisted; read/list;
  update; soft-delete) under RBAC + RLS with audit logging.
- ADR-0018 (D-1…D-5): no `property` table (JSONB subject); `org_id` added to
  `claim_evidence`/`run_event` for RLS; `evidence.embedding`/HNSW deferred to M2.
- No AI/Gemini code; `app/llm_gateway/` unchanged.

### Planned (next)
- M1.2 (4-role pipeline + Gemini adapter + connectors + run execution).

---

## Architecture & documentation history

> Pre-code design milestones (dated), preserved for context.

### 2026-08-07 — Engineering package frozen (Architecture V2 Lean v2.0.0)
- **Added** Founder Decision Pack, 15 Architecture Decision Records,
  Decision Quality Specification, Blueprint Freeze (with change-management
  process), Sprint 0 plan, and Engineering Readiness Review (recommendation:
  **GO** for Sprint 0).
- **Frozen** the V2 Lean architecture at **v2.0.0** as the implementation
  baseline.

### 2026-08-07 — V2 Lean Blueprint
- **Added** the 18-document V2 Lean blueprint in `docs-v2/`: 4-role AI pipeline,
  modular monolith (`api` + `worker`), PostgreSQL + JSONB + pgvector (no graph),
  qualitative confidence bands, and first-class Trust, Explainability,
  Evaluation, Outcome-feedback, Safety, and Cost-Governance subsystems.
- **Changed** the design direction from platform-first (V1) to product-first
  (lean, PMF-focused).

### 2026-08-07 — V1 Blueprint (reference)
- **Added** the original 13-part technical blueprint in `docs/` and the
  `project.md` handoff log. Retained for reference and migration context.

[Unreleased]: https://example.com/decisionos/compare/main...HEAD
