# DecisionOS — Project Handoff & Progress Log

> **Purpose of this file:** a single, self-contained context document. Hand it to any AI or person and they will understand *what DecisionOS is*, *what has been decided so far*, *where everything lives*, and *what to do next* — without needing the original chat history.
>
> **Keep this file updated** after every significant piece of work. It is the project's source of truth for status.

- **Project:** DecisionOS
- **Tagline:** "The AI Operating System for Every Important Decision."
- **Location:** `/home/test/DecisionOS/`
- **Current phase:** Implementation — **M0.1 + M0.2 + M1.1 + M1.2 complete and verified**. M1.2 delivered the runnable MVP end-to-end: the four-role pipeline + DB-backed run state machine + worker, the LLM gateway with a real Gemini adapter (behind the gateway; fake provider in tests), stub connectors, evidence/claims/report with provenance, idempotent runs, SSE, report sharing, outcomes, and cost/budget. Next: **M2 (semantic recall + Trust bands + explainability; not started)**. Architecture frozen at **V2 Lean v2.0.0** (+ ADR-0017, ADR-0018, ADR-0019).
- **Authoritative design:** **V2 Lean Blueprint** in [`docs-v2/`](docs-v2/). The earlier V1 blueprint was **superseded** (see Change Log); it must **not** be used as a build target.
- **Last updated:** 2026-08-07

---

## 1. What DecisionOS Is (one paragraph)

DecisionOS is an AI decision-intelligence product that answers one high-stakes question — **"Should I buy this property?"** — by researching trusted sources, verifying the evidence, reasoning across it, explaining *why*, highlighting risks, and recommending an action with a transparent **confidence band** (High / Medium / Low / Insufficient) and a full evidence trail. It is built **product-first**: Property Intelligence is the only domain in V1, on the smallest architecture that can grow into a multi-domain platform *after* product-market fit. Every claim is sourced; when the evidence isn't good enough, it says **"Insufficient Evidence"** rather than guessing.

---

## 2. Current Status

| Item | Status |
|------|--------|
| Product direction (Founder Decision Pack) | ✅ Frozen |
| V2 Lean architecture (18 docs) | ✅ Frozen at v2.0.0 |
| Architecture Decision Records (15) | ✅ Complete |
| Decision Quality Specification | ✅ Complete |
| Sprint 0 plan + Engineering Readiness Review | ✅ Complete (**GO** for Sprint 0) |
| Git repository + governance files | ✅ Initialized |
| **M0.1 Repository Foundation** | ✅ **Complete** (api+worker skeleton, health, logging, Docker, CI; verified) |
| **M0.2 Auth & Tenancy** | ✅ **Complete** (Argon2id, JWT+rotating refresh+reuse detection, Google OIDC, RBAC, PostgreSQL RLS in api+worker, rate limiting; 24 tests vs real PG+Redis) |
| **M1.1 Domain config + data model** | ✅ **Complete** (Property `DomainConfig`; full decision-side schema in migration 0002 + RLS; decision CRUD; 37 tests vs real PG+Redis) |
| **M1.2 Pipeline + Gemini gateway + connectors + orchestration** | ✅ **Complete** (4-role pipeline, run state machine + worker, Gemini adapter behind the gateway, stub connectors, evidence/claims/report + provenance, idempotency, SSE, sharing, outcomes, cost/budget; **81 tests** vs real PG+Redis; ADR-0019) |
| M2 (semantic recall + Trust bands + explainability) | ⬜ Next |
| Infrastructure provisioned | ❌ Not started (OQ-4 vendor undecided) |

**Next logical step:** resolve open questions OQ-1/2/3/7 (see §6), then execute **Sprint 0** ([docs-v2/sprint-0.md](docs-v2/sprint-0.md)) — scaffold the monorepo per [docs-v2/15-folder-structure.md](docs-v2/15-folder-structure.md).

---

## 3. Where Everything Lives

**Authoritative blueprint:** [`docs-v2/`](docs-v2/00-README.md) — start at `00-README.md`. Key documents:

| Area | Document |
|------|----------|
| Product direction (source of truth) | [founder-decision-pack.md](docs-v2/founder-decision-pack.md) |
| Blueprint index + defaults + open decisions | [00-README.md](docs-v2/00-README.md) |
| Architecture (modular monolith) | [03-architecture.md](docs-v2/03-architecture.md) |
| AI pipeline (4 roles) | [04-ai-pipeline.md](docs-v2/04-ai-pipeline.md) |
| Data model (Postgres+JSONB+pgvector) | [05-data-model.md](docs-v2/05-data-model.md) |
| Trust & Explainability | [06-trust-and-explainability.md](docs-v2/06-trust-and-explainability.md) |
| Evaluation & Outcomes | [07-evaluation-and-outcomes.md](docs-v2/07-evaluation-and-outcomes.md) |
| Safety & Security | [08-safety-and-security.md](docs-v2/08-safety-and-security.md) |
| Cost Governance | [09-cost-governance.md](docs-v2/09-cost-governance.md) |
| Connectors | [10-connectors.md](docs-v2/10-connectors.md) |
| Decision Quality Specification | [decision-quality-specification.md](docs-v2/decision-quality-specification.md) |
| Architecture Decision Records (15) | [adr/README.md](docs-v2/adr/README.md) |
| What's locked & how to change it | [blueprint-freeze.md](docs-v2/blueprint-freeze.md) |
| What to build first | [sprint-0.md](docs-v2/sprint-0.md) |
| Are we ready to build? | [engineering-readiness-review.md](docs-v2/engineering-readiness-review.md) |
| Lean → platform migration | [17-migration-path.md](docs-v2/17-migration-path.md) |

> **V1 note:** an earlier, platform-first V1 blueprint was produced and then **superseded** by V2 (see Change Log). It is retained only as historical reference and is **not** an authoritative source or a build target. Do not follow the V1 layout (`services/`, `packages/`, `modules/`, graph DB, multi-agent) — V2 replaces it.

---

## 4. Architecture at a Glance (V2 Lean)

- **Shape:** modular monolith — exactly two runtimes, **`api`** + **`worker`** — sharing internal packages under `app/`. No microservices, no Kubernetes for the MVP.
- **AI pipeline (4 roles):** `Planner → Research (tools/connectors, in parallel) → Reasoning + Verification → Report Generator`, streamed live via SSE. Specialists are tools+prompts, **not** autonomous agents.
- **Data:** PostgreSQL + JSONB + pgvector — one datastore. **No graph database** (schema is graph-ready for later).
- **Confidence:** qualitative **bands** computed by a deterministic rubric in the `trust` package — never chosen by a model.
- **First-class subsystems:** Trust, Explainability, Evaluation (golden sets + regression + hallucination tracking), Outcome feedback, AI Safety (injection/PII/egress), Cost Governance.
- **Core rules:** *no claim without evidence*; *treat all fetched content as untrusted data*; *all model/tool calls via the `llm_gateway`*; *all DB access via `store`, which sets the RLS org context in both `api` and `worker`*.

---

## 5. Chosen Technology Defaults (V2)

| Area | Choice |
|------|--------|
| Backend | Python 3.12 + FastAPI (async, typed) |
| Frontend | Next.js + React + TypeScript + Tailwind |
| Datastore | PostgreSQL 16 + JSONB + **pgvector** (one engine; no graph) |
| Cache / Queue | Redis 7 + a DB-backed run state-machine (**no Celery/Temporal** for MVP) |
| Object storage | S3 (MinIO in dev) |
| LLM strategy | **Google Gemini API** (hosted; not local AI) behind the provider-agnostic **`app/llm_gateway`** — Gemini Pro reasons, Gemini Flash extracts (ADR-0016). Adapter built in M1.2 |
| Auth | JWT access + rotating refresh (reuse detection), OAuth2/OIDC, Argon2id |
| Tenancy | Shared DB + **Row-Level Security** (enforced in `api` and `worker`) |
| Runtimes | **`api` + `worker`** (modular monolith) |
| Deploy | Docker → single-region managed cloud (managed Postgres/Redis/container host); no K8s pre-Enterprise |
| Repo | Monorepo; one `app/` Python package, `apps/web` frontend |

Full rationale: [docs-v2/adr/](docs-v2/adr/README.md).

---

## 6. Open Questions to Resolve (do not block Sprint 0)

Tracked in [blueprint-freeze.md §6](docs-v2/blueprint-freeze.md):

| # | Question | Needed by |
|---|----------|-----------|
| OQ-1 | The specific 5–8 Property data sources (coverage + license) | Sprint 1 (M1.2) |
| OQ-2 | LLM provider(s) behind the gateway | Sprint 1 |
| OQ-3 | Embedding model + dimensions for pgvector | Sprint 1 |
| OQ-4 | Managed cloud vendor | Before first prod deploy (Sprint 0 wk 1) |
| OQ-5 | Report export priority (web vs PDF first) | M4 |
| OQ-6 | Human-review trigger policy for MVP | M3 |
| OQ-7 | Launch geography (drives licensable sources) | Sprint 1 |

Any change to a frozen decision requires a new ADR via the [change-management process](docs-v2/blueprint-freeze.md#8-change-management-process-after-freeze).

---

## 7. Important Notes / Caveats

- **Design-only:** no running code yet; the blueprint + governance are the deliverables so far.
- **Placeholder numbers:** market/pricing figures in [docs-v2/01-vision-and-product.md](docs-v2/01-vision-and-product.md) are directional, not verified.
- **Advisory, not executing:** DecisionOS is decision *support*; it never executes financial transactions and is not licensed legal/financial advice.
- **Safety posture:** all external/fetched content is treated as untrusted *data*, never instructions — see [docs-v2/08-safety-and-security.md](docs-v2/08-safety-and-security.md).
- **Separate project:** DecisionOS is standalone and unrelated to the `price_tracker` project the tooling environment originally pointed at.

---

## 8. How to Continue (for the next AI or developer)

1. **Read** [docs-v2/00-README.md](docs-v2/00-README.md) and the [Founder Decision Pack](docs-v2/founder-decision-pack.md) first, then the numbered V2 docs.
2. **Resolve** OQ-1/2/3/7 (§6); record each decision as a new ADR in [docs-v2/adr/](docs-v2/adr/README.md).
3. **Execute** [docs-v2/sprint-0.md](docs-v2/sprint-0.md) — scaffold the monorepo exactly per [docs-v2/15-folder-structure.md](docs-v2/15-folder-structure.md) (one `app/` package + `apps/web`), then auth + tenancy (RLS), worker plumbing, testing, CI/CD.
4. **Follow** [docs-v2/16-coding-standards.md](docs-v2/16-coding-standards.md) and the [Decision Quality Specification](docs-v2/decision-quality-specification.md) for all code.
5. **Do not** reintroduce V1 concepts (multi-agent runtime services, module SDK/marketplace, graph DB, `services/`/`packages/`/`modules/` layout) without an accepted ADR.
6. **Update this file** whenever you complete work, make a decision, or change direction.

---

## 9. Change Log

| Date | Change |
|------|--------|
| 2026-08-07 | Created the V1 (platform-first) technical blueprint in `docs/` (design phase). Created this handoff file. No code. |
| 2026-08-07 | Performed two architecture reviews (contradiction audit + strategic simplification review). |
| 2026-08-07 | Produced the **V2 Lean Blueprint** (18 docs in `docs-v2/`) — now authoritative: 4-role pipeline, modular monolith (`api`+`worker`), Postgres+JSONB+pgvector (no graph), confidence bands, first-class Trust/Explainability/Evaluation/Outcome/Safety/Cost subsystems, migration path preserved. Property-only. **Superseded V1.** |
| 2026-08-07 | Produced the pre-implementation package in `docs-v2/`: Founder Decision Pack, 15 ADRs, Decision Quality Spec, Blueprint Freeze (frozen **v2.0.0** + change process), Sprint 0 plan, Engineering Readiness Review (**GO**, 4.0/5). |
| 2026-08-08 | Established the append-only engineering journal `docs-v2/development-log.md`. |
| 2026-08-08 | **Implemented M0.1 (Repository Foundation).** `app/` monolith (api+worker), health endpoints, structured JSON logging, error handling, Docker + Compose, CI (lint/type/test/eval-gate/scan/build; deploy disabled per OQ-4), pre-commit, import-linter boundaries, Next.js shell. Verified locally: ruff/mypy-strict/import-linter/pytest(8)/eval-gate + frontend npm ci/typecheck/lint/build. First milestone entry recorded in the development log. **Stopped for approval before M0.2.** |
| 2026-08-22 | **Implemented the initial production frontend (`apps/web`).** Real Next.js 14 (App Router) + strict TS + Tailwind app wired to the live API: landing, auth (JWT + refresh cookie + CSRF), dashboard, create-decision wizard, decision workspace (overview/evidence/claims/report) with **live SSE run progress**, verdict + provenance, editorial report, public share (`/r/{token}`), outcome capture; dark/light design system, SVG/CSS Decision Core, ⌘K palette, RBAC-aware UI, no fabricated data. Added read-only `GET /decisions/{id}/runs` (backend) + regression test. **Verified end-to-end in a browser** (fake provider): signup→decision→run→Complete verdict "Buy with caution" 5/5→report. Frontend typecheck/lint/build clean; backend ruff/mypy(117)/import-linter(5)/**pytest 84**. |
| 2026-08-13 | **Implemented M1.2 (Analysis pipeline + LLM gateway (Gemini) + connectors + run orchestration).** Four-role pipeline (Planner→Research→Reason+Verify→Report) on a DB-backed, crash-safe/resumable run state machine (ADR-0014) + Redis queue worker + reaper; provider-agnostic LLM gateway with a **real Gemini adapter** (SDK confined to `app/llm_gateway`, import-linter enforced) + deterministic fake provider for tests; 3 stub connectors + scheduler; immutable attributed evidence; deterministic claims with provenance + **insufficient-evidence gate**; basic report; **idempotent** run creation; **SSE**; revocable public report sharing (token-scoped RLS, no privileged role); outcomes; per-run token/cost + budget. New run/report/share/outcome API, migration 0003, `scripts/demo.py`. New **ADR-0019**. Verified: ruff/mypy-strict(116)/import-linter(**5**)/**81 pytest vs real PG+Redis**/alembic up+down+up/eval-gate/demo + worker+API smoke. No local AI; no real Gemini calls in tests (fake provider); protected commits intact. **Stopped before M2.** |
| 2026-08-09 | **Implemented M1.1 (Property domain config + decision data model).** `app/domain` Property `DomainConfig` (intake/checklist/verdicts/report sections); migration 0002 creates the full remaining decision-side schema (decision, report_run, source, evidence, claim, claim_evidence, report, report_share, run_event, outcome) with RLS + grants + CHECK constraints + the deferred `idempotency_key.run_id` FK; decision CRUD (validated create→`ready`, invalid→422, soft-delete) under RBAC/RLS + audit. New **ADR-0018** (D-1…D-5; org_id added to claim_evidence/run_event; embedding deferred to M2). Verified: ruff/mypy-strict(75)/import-linter(4)/**37 pytest vs real PG+Redis**/alembic up+down+up/eval-gate. No AI/Gemini; `app/llm_gateway/` untouched. **Stopped before M1.2.** |
| 2026-08-09 | **Implemented M0.2 (Auth & Tenancy).** 8-table schema + Alembic + RLS + non-privileged app role; Argon2id, JWT + rotating refresh + reuse detection (family revocation), signup/login/logout, Google OIDC (Authlib, provider-agnostic) + callback, Owner/Member/Viewer RBAC, invite/accept, tenant context + **PostgreSQL RLS enforced in api and worker** (negative cross-tenant isolation proven), Redis rate limiting, audit logging, readiness integration. New **ADR-0017**. Verified: ruff/mypy-strict(57)/import-linter(4)/**24 pytest vs real PG+Redis**/alembic up+down+up/eval-gate. No AI/Gemini; `app/llm_gateway/` untouched. **Stopped before M1.** |
| 2026-08-08 | **Gemini provider correction (docs + config only; no client code).** Resolved OQ-2: **Google Gemini API** is the MVP LLM provider (hosted, not local AI) behind the provider-agnostic `app/llm_gateway`. Added [ADR-0016](docs-v2/adr/0016-gemini-mvp-provider.md); removed "self-hosted model" PII language (now redaction-before-Gemini); named `DECISIONOS_LLM_PROVIDER`/`GEMINI_API_KEY`/`GEMINI_MODEL`/`GEMINI_MODEL_REASONING` in settings + `.env.example` (no key, no SDK, no calls). Gemini adapter deferred to M1.2. M0.1 commit untouched; M0.2 not started. |
| 2026-08-07 | Initialized the professional Git repository (LICENSE, README, CONTRIBUTING, CODE_OF_CONDUCT, SECURITY, CHANGELOG, .editorconfig, .gitattributes, comprehensive .gitignore); branch `main`. |
| 2026-08-07 | **Aligned repository to V2:** rewrote this handoff to be V2-authoritative; fixed `Makefile` and `.env.example` to the V2 layout (removed `services/api` paths); removed empty V1 scaffold directories (`services/`, `packages/`, `modules/`, `infra/k8s`, `infra/docker`). No V1-layout references remain in active files. |
