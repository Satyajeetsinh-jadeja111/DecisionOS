# DecisionOS — Development Log (Engineering Journal)

> The permanent engineering journal for DecisionOS, for the lifetime of the project.
> It records what actually happened during implementation — decisions, bugs, lessons,
> debt, performance, and follow-ups — milestone by milestone.

## Rules (read before writing)

- **APPEND ONLY.** Add new entries at the bottom. **Never rewrite, edit, reorder, or delete a previous entry** — not even to fix a mistake.
- **One entry per _completed_ milestone** (e.g. M0.1, M0.2, M1.1, …). Do not log a milestone as complete until it actually is.
- **Corrections go forward, not backward.** If a past entry was wrong or a decision was reversed, write a **new** entry that references the old one (e.g. "Correction to M0.1: …"). The historical record stays intact on purpose.
- **Be honest.** Record real bugs, real debt, and things that went wrong — this journal is only valuable if it is truthful. Never smooth over failures.
- **Reference the blueprint.** Cite the ADRs and docs-v2 sections each milestone relates to, so decisions stay traceable.
- **Keep it factual and dated.** Every entry starts with the date it was written.

## Entry template (copy for each completed milestone)

```
### <MILESTONE ID> — <short title>
- **Date:** YYYY-MM-DD
- **Status:** Completed
- **What was implemented:** <concise summary of scope actually delivered>
- **Related ADRs:** <ADR-00xx, …> and docs-v2 sections
- **Architectural decisions made during implementation:** <choices made while building that weren't already in the blueprint; each with a one-line why. If any touched frozen architecture, note the ADR raised per the change-management process.>
- **Bugs encountered:** <notable bugs + how they were resolved>
- **Lessons learned:** <what we'd do differently / what to remember>
- **Technical debt:** <shortcuts taken, with a pointer to where they're tracked / when they must be repaid>
- **Performance observations:** <measurements or notes; "n/a — not yet measurable" is acceptable when true>
- **Follow-up work:** <concrete items spawned for later milestones>
```

---

## Entries

### Baseline — Engineering log established (context entry, not a milestone)
- **Date:** 2026-08-08
- **Status:** Context / baseline (no milestone completed yet)
- **What was implemented:** Nothing yet — this entry establishes the journal and captures the starting state so future milestone entries have a reference point.
- **Project state at baseline:**
  - Architecture **frozen** at **V2 Lean v2.0.0** ([blueprint-freeze.md](blueprint-freeze.md)); `docs-v2/` is the single source of truth.
  - Pre-implementation engineering package complete: [Founder Decision Pack](founder-decision-pack.md), 15 ADRs ([adr/](adr/README.md)), [Decision Quality Specification](decision-quality-specification.md), [Sprint 0 plan](sprint-0.md), [Engineering Readiness Review](engineering-readiness-review.md) (verdict: **GO**, 4.0/5).
  - Git repository initialized and professionalized (LICENSE, README, CONTRIBUTING, CODE_OF_CONDUCT, SECURITY, CHANGELOG, .editorconfig, .gitattributes, comprehensive .gitignore); branch `main`; V1 blueprint retained as a labeled superseded archive under `docs/`.
  - **No application code exists yet.**
- **Related ADRs:** all of [ADR-0001…0015](adr/README.md) (the frozen baseline this journal will track against).
- **Architectural decisions made during implementation:** None yet.
- **Bugs encountered:** None yet.
- **Lessons learned:** None yet — captured going forward.
- **Technical debt:** None yet.
- **Performance observations:** None yet (nothing runs).
- **Follow-up work / next milestone:** **M0.1 (Repository Foundation)** — planned and **awaiting approval** (implementation plan, assumptions, and contradictions were presented; not yet started). Its completion will be the first milestone entry appended below.

<!-- Append new milestone entries below this line. Do not modify anything above it. -->

### M0.1 — Repository Foundation
- **Date:** 2026-08-08
- **Status:** Completed
- **What was implemented:** The runnable monorepo foundation (roadmap §14.3 "Repo, CI, skeleton").
  - `app/` Python monolith with two runtimes: `api` (`app.main:app`) and `worker` (`app.worker`).
  - `app/core`: typed `pydantic-settings` config, stdlib structured-JSON logging with `request_id`/`run_id` contextvars, RFC-9457 `problem+json` error handlers, request-id middleware.
  - `app/api`: honest, connectivity-only health endpoints — `/v1/health/live` and `/v1/health/ready` (Postgres `SELECT 1` + Redis `PING`, bounded by timeout).
  - `app/store`: async SQLAlchemy engine + Redis client (connectivity only; no models/migrations).
  - `app/eval`: empty eval-gate placeholder wired into CI (blocks from M2).
  - Structural packages (`domain`, `pipeline`, `llm_gateway`, `connectors`, `trust`, `explain`, `safety`, `cost`, `models`, `schemas`, `migrations`) created as importable packages with boundary READMEs (no placeholder logic).
  - `apps/web`: Next.js + TS + Tailwind blank **unauthenticated** shell.
  - Tooling: `pyproject.toml` (ruff, mypy --strict, pytest, import-linter contracts), `Dockerfile` (one image/two entrypoints), `docker-compose.yml` (api/worker/web/db-pgvector/redis/minio), `.dockerignore`, `.pre-commit-config.yaml`, GitHub Actions CI (lint → types → tests → eval-gate → security scan → build; deploy job disabled), tests, `eval_data/`, `infra/` (empty).
- **Related ADRs:** 0001 (modular monolith), 0002 (FastAPI), 0003 (Next.js), 0004–0006 (Postgres/JSONB/pgvector engine), 0009 (gateway boundary via import-linter), 0012 (Docker Compose), 0013 (Redis), 0014 (worker leaves room for the state-machine — not built here), 0015 (`store` structured for RLS — policies deferred). Docs: sprint-0.md (Tracks A/B/C/G/H1/H4/I/J), 14-roadmap §14.3, 15-folder-structure, 13-devops, 16-coding-standards.
- **Architectural decisions made during implementation (within the approved plan; frozen architecture unchanged):**
  - Health `/ready` wraps each probe in `asyncio.wait_for` so readiness is deterministic and never hangs.
  - Settings give dev defaults for `database_url`/`redis_url` (stack runnable out of the box); fail-fast is demonstrated via a `Literal` `environment` field rather than a required-without-default secret (avoids import-time footguns pre-auth).
  - Stdlib JSON logging via `contextvars` (no structlog), per the approved plan.
  - CI deploy stage present but disabled with `if: ${{ false }}`, referencing OQ-4 — no cloud provider chosen.
  - import-linter contracts declared now (layers + "infra must not import api/main") so boundaries are enforced from day one.
  - Generated and committed `apps/web/package-lock.json` (npm registry was reachable), enabling reproducible `npm ci` in CI and Docker.
- **Bugs encountered:**
  - Ruff isort treated `app` as third-party → import-order churn; fixed with `known-first-party = ["app"]`.
  - First `conftest.py` set env before imports → E402/unused-noqa churn; restructured to set env at import and import the app lazily inside the fixture.
  - `ruff format` reflowed two files (logging timestamp line, test `LogRecord`) — accepted the formatter's output.
- **Lessons learned:**
  - Set isort `known-first-party` at project creation to avoid churn.
  - Keep env-dependent imports lazy in test fixtures.
  - Bounded timeouts in health probes make the readiness test fast and deterministic without a live DB.
- **Technical debt:**
  - No integration tests against a real Postgres/Redis yet (testcontainers) — the `/ready` test only asserts the honest "down" path; full integration lands in M0.2 with the schema.
  - Alembic env not initialized; `make migrate` is non-functional until M0.2/M1.1.
  - OTel distributed tracing (G3) and rate-limiting middleware (G4) deferred; only structured logging + request-id are in place.
  - CI: deploy disabled (OQ-4); `pip-audit`/Trivy are report-only (non-blocking) in M0.1.
  - `starlette.testclient` emits an httpx deprecation warning (upstream library note; harmless).
- **Performance observations:**
  - Backend test suite: 8 tests in ~0.5s. Readiness probes bounded at 2s each (sub-second failure on unreachable hosts locally).
  - Frontend production build compiled successfully; `/` route 137 B, First-Load JS ≈ 87 kB.
  - No runtime throughput to measure yet (no pipeline).
- **Verification performed (this environment):** ruff check + ruff format --check, mypy --strict (27 files), import-linter (2 contracts KEPT), pytest (8 passed), eval-gate (exit 0) — all on a Python 3.10 venv (blueprint target is 3.12; run via `PYTHONPATH`). Frontend: `npm ci`, `tsc --noEmit`, `next lint`, `next build` — all pass. YAML/JSON configs validated. **NOT executed locally:** `docker build`, `docker compose up`, and the GitHub Actions pipeline (no Docker daemon/Actions runner used) — authored and statically validated only.
- **Follow-up work / next milestone:** **M0.2 — Auth & Tenancy** (DB schema + Alembic + models; JWT + rotating refresh + OAuth; minimal RBAC; RLS enforced in api **and** worker with an automated cross-tenant isolation test; enable the `/ready` DB/Redis integration test; add rate-limiting). Also: resolve **OQ-4** to enable the deploy stage; consider making dependency/image scans blocking once baselined.

### Correction — LLM provider resolved to Google Gemini API (docs + config only)
- **Date:** 2026-08-08
- **Status:** Architecture decision recorded (not a milestone; no feature implementation)
- **What was implemented:** A design correction resolving OQ-2. **Google Gemini API** is the MVP LLM provider — a **hosted external API, not local AI** — accessed only through the provider-agnostic `app/llm_gateway`. This change is **documentation + configuration names only**: no Gemini client/adapter, no SDK dependency, and no API calls (all deferred to M1.2).
  - New [ADR-0016](adr/0016-gemini-mvp-provider.md) (Accepted); ADR index updated. ADR-0009 left intact and **not superseded**.
  - Removed the "self-hosted/local model" PII mitigation from `08-safety-and-security.md` (§A.2) and the self-hosted routing option from `09-cost-governance.md` (§9.3); PII handling is now **minimize + redact before the Gemini call**, plus provider retention/DPA, API-key protection, and Gemini egress allow-listing.
  - Named the concrete provider in `00-README.md`, `04-ai-pipeline.md` (principle stays model-agnostic), `blueprint-freeze.md` (OQ-2 resolved, version → v2.1.0), `07-evaluation-and-outcomes.md` (record model id/version + usage metadata; golden set stays provider-independent), `project.md`, and `app/llm_gateway/README.md`.
  - Added optional settings in `app/core/config.py` and `.env.example`: `DECISIONOS_LLM_PROVIDER=gemini`, `DECISIONOS_GEMINI_API_KEY` (SecretStr, blank), `DECISIONOS_GEMINI_MODEL=gemini-2.5-flash`, `DECISIONOS_GEMINI_MODEL_REASONING=gemini-2.5-pro`. Docker Compose forwards config via `env_file` (comment only; `web` never receives the key).
- **Related ADRs:** **0016** (new), 0009 (complemented, intact); docs 04/07/08/09/00; blueprint-freeze v2.1.0.
- **Architectural decisions made during implementation:**
  - API key modelled as `pydantic.SecretStr` so it is masked in reprs/logs (defensive; the key is unused until M1.2).
  - Model IDs are **configurable settings**, not hard-coded behavior; recommended defaults (`gemini-2.5-flash` / `gemini-2.5-pro`) are to be confirmed against Google's current Gemini API model list at M1.2 (no web/API calls made now).
  - An import-linter contract forbidding the Google GenAI SDK outside `app.llm_gateway` will be added in **M1.2** (no such SDK exists yet).
  - Noted that Google is now both the OAuth provider (M0.2) and the LLM provider (M1.2) — **separate credentials/concerns**, not conflated.
- **Bugs encountered:** None (documentation/config change).
- **Lessons learned:** The gateway boundary (ADR-0009/§15.5) made this a naming/config exercise rather than a redesign — the value of choosing the choke point early. The only substantive design shift was re-basing PII protection off a local model onto pre-call redaction.
- **Technical debt:** Gemini adapter + SDK + import-linter SDK contract + per-model pricing table are M1.2. `DECISIONOS_GEMINI_MODEL*` defaults must be re-verified against the live Gemini API at M1.2.
- **Performance observations:** n/a (no runtime change).
- **Verification performed:** ruff, ruff-format, mypy --strict, import-linter, pytest (8), eval-gate — all pass after the config change; settings load with the new fields; no real API key present; no Gemini SDK / local-AI dependency introduced (`pyproject.toml` unchanged).
- **Follow-up work:** M1.2 — implement the Gemini adapter behind the generic provider interface in `app/llm_gateway`, add the SDK dependency + import-linter contract, wire token/cost metering and eval model-version tagging. **M0.1 unchanged; M0.2 remains the next milestone and is not started.**

### M0.2 — Authentication & Tenancy
- **Date:** 2026-08-09
- **Status:** Completed
- **What was implemented:** The full auth + multi-tenancy layer on the M0.1 foundation.
  - **DB:** Alembic + SQLAlchemy models for all 8 tables (`organization`, `user`, `membership`, `auth_session`, `auth_identity`, `invitation`, `idempotency_key`, `audit_log`); UUIDv7 PKs, `timestamptz`, soft-delete/append-only per blueprint; `citext` + pgvector extensions; migration 0001 creates the schema, RLS policies, and the non-privileged app role + grants (audit_log append-only).
  - **Auth:** Argon2id passwords; JWT access + rotating refresh (hash-only storage) with **reuse detection → family revocation**; signup/login/logout/refresh; HttpOnly+Secure+SameSite refresh cookie + double-submit CSRF.
  - **OAuth:** provider-agnostic OIDC (Authlib) with a Google adapter + `GET /auth/oauth/{provider}/callback` (state/nonce/PKCE via Redis); account linking.
  - **Tenancy/RBAC:** org/membership, Owner/Member/Viewer enforced server-side; tenant context from verified JWT (`org`/`role`).
  - **RLS:** non-privileged runtime role (`NOBYPASSRLS`); transaction-local GUCs (`app.current_org`, `app.current_user`, `app.invite_token`); enforced in **api and worker**; **negative cross-tenant isolation proven at the PostgreSQL layer**.
  - **Worker:** `run_in_tenant(org_id, work)` (context from trusted job data). **Redis rate limiting** (per-IP pre-auth, per-user/org authed; 429 + Retry-After). **Readiness** integration test against real PG+Redis. **Audit logging** for auth/org events. Security headers + CORS.
- **Related ADRs:** **0017** (new — auth/tenancy decisions), 0004–0006 (Postgres/JSONB/pgvector), 0013 (Redis), 0014 (worker context), 0015 (RLS). **ADR-0016 untouched; zero AI/Gemini code.**
- **Architectural decisions made during implementation (recorded in ADR-0017):** two extra GUCs (`current_user`, `invite_token`) enable the membership/invite bootstrap **without weakening org-RLS**; the app role is created inside migration 0001 (atomic with grants; password from settings, not the file); `datetime`→`timestamptz` via the Base `type_annotation_map`; family revocation is committed in its own transaction **before** raising 401; pgvector extension creation is tolerant where the extension is absent (no vector columns in M0.2).
- **Bugs encountered (all fixed):** INET column rejected TestClient's `testclient` host → added a validated `client_ip` (store only real IPs); naive-vs-aware datetime error → mapped all datetimes to `timestamptz`; async engine reused across pytest event loops → `NullPool` in tests + per-test cache clear; test auth rate-limit exhaustion (shared IP) → disabled rate limiting for general tests + a dedicated rate-limit test + `get_settings` cache clear per test; **reuse-detection family revocation was rolled back because the 401 was raised inside the transaction** → split detect/act into separate committed transactions.
- **Lessons learned:** commit security side-effects (family revocation) before raising; use transaction-local `set_config(..., true)` for tenant context (pooling-safe); set the SQLAlchemy `timestamptz` mapping and isort/DB-role config up front.
- **Technical debt:** refresh re-derives the default org (no stored active-org / org-switch UI yet); OTel distributed tracing still deferred; the Google OIDC **network** path (discovery/JWKS/token exchange) is implemented but exercised only via a mocked provider (no live Google in M0.2); MFA / password-reset / email-verification are out of scope (Beta); a stronger production `jwt_secret`/app-role password must come from the secret store.
- **Performance observations:** full suite (24 tests, unit + integration) runs in ~4.5s against a local PostgreSQL + Redis.
- **Verification performed (this environment):** ruff, ruff-format, mypy --strict (57 files), import-linter (4 contracts KEPT), **pytest 24 passed against a real PostgreSQL + Redis**, Alembic upgrade→downgrade→upgrade smoke, eval-gate. Run on a **Python 3.10 venv** (blueprint targets 3.12; CI uses 3.12). **Docker/testcontainers were unavailable** (no daemon; sudo needs a password), so integration ran against a **local PostgreSQL 14 + `redis-server`** with the migration's pgvector step tolerated (pgvector not installable here); CI runs the same tests against `pgvector/pgvector:pg16` + `redis:7` service containers. **NOT executed locally:** `docker build`, `docker compose up`, and the GitHub Actions pipeline — authored and (YAML) validated only. `pip-audit`/Trivy remain report-only.
- **Follow-up work / next milestone:** **M1.1 — Property domain config + data model** (decisions/report_run/evidence tables; add the `idempotency_key.run_id` FK). Gemini adapter remains **M1.2**. **M1 is not started; awaiting approval.**

### M1.1 — Property Domain Config & Decision Data Model
- **Date:** 2026-08-09
- **Status:** Completed
- **What was implemented:**
  - **Property `DomainConfig`** (`app/domain`): intake schema (address required + optional budget/intended_use/notes), research checklist (5 critical + 2 non-critical items), verdict space (buy / buy_with_caution / do_not_buy / insufficient_evidence), report sections; a `get_domain(key)` registry (code-level, not an SDK — ADR-0011).
  - **Decision data model** (migration 0002): the full remaining decision-side schema — `decision, report_run, source, evidence, claim, claim_evidence, report, report_share, run_event, outcome` — with UUIDv7 PKs, `timestamptz`, JSONB, indexes, CHECK constraints (D-4), org-RLS on all tenant-owned tables, grants for the non-privileged role, `evidence`/`run_event` append-only (INSERT/SELECT only), and the deferred `idempotency_key.run_id → report_run.id` FK (O-8).
  - **Decision CRUD** (`app/api/decisions.py` → `app/services/decision.py` → `app/store/repositories/decisions.py`): create (validates via domain config → `status='ready'`; invalid → 422, not persisted), read/list, update, **soft-delete**; audit rows for `decision.create/update/delete`. RBAC: create/update/delete require Owner/Member; read allowed for Viewer.
- **Related ADRs:** **0018** (new — decision data model, D-1…D-5), 0004–0006, 0011, 0015 (RLS), 0017. **ADR-0016 untouched; no AI/Gemini code; `app/llm_gateway/` unchanged.**
- **Architectural decisions (ADR-0018, all pre-approved):** D-1 no `property` table (subject is JSONB + domain config); **D-2 added `org_id` + RLS to `claim_evidence` and `run_event`** (blueprint extension — RLS can't cascade through FKs; noted in 05); **D-3 deferred `evidence.embedding` + HNSW to M2** (no pgvector dependency in M1.1); D-4 CHECK constraints for status/verdict/band/stance/relation; D-5 valid decision → `status='ready'`, invalid → 422 never persisted. `source` stays global (no RLS).
- **Bugs encountered:** none of note (reused the M0.2 harness + tenant-context mechanism; `Sequence` vs `list` mypy fix on the new pydantic-ValidationError handler).
- **Lessons learned:** reusing `tenant_session` + the org-RLS pattern made new tenant tables a mechanical, uniform addition; adding `org_id` to join/child tables is necessary because RLS does not follow foreign keys.
- **Technical debt:** `evidence.embedding` + HNSW still owed at M2; the `report_run.verdict` CHECK is MVP/property-specific (revisit for multi-domain); run/report/outcome/share endpoints + their logic are M1.2+ (tables exist, unused).
- **Performance observations:** full suite (37 tests: 15 unit + 22 integration) ~6s against local PostgreSQL + Redis.
- **Verification performed:** ruff, ruff-format, mypy --strict (75 files), import-linter (4 contracts), **pytest 37 passed vs real PostgreSQL + Redis**, Alembic upgrade→downgrade→upgrade, eval-gate. Same local env as M0.2 (Python 3.10 venv; local PostgreSQL 14 + `redis-server`; no Docker/testcontainers; pgvector not required per D-3). Docker build / GitHub Actions not executed locally.
- **Follow-up work / next milestone:** **M1.2 — 4-role pipeline + gateway (Gemini adapter, ADR-0016) + connectors + evidence persistence + run state-machine + SSE.** **M1.2 is not started; awaiting approval.**

<!-- Append new milestone entries below this line. Do not modify anything above it. -->

### M1.2 — Analysis Pipeline, LLM Gateway (Gemini), Connectors & Run Orchestration
- **Date:** 2026-08-13
- **Status:** Completed
- **What was implemented:** The full runnable MVP on the M1.1 data model — a property decision now goes signup → decision → run → analysis → evidence → claims → verdict → report → retrieve → outcome → share, end-to-end.
  - **LLM Gateway (ADR-0009/0016):** provider-agnostic gateway with output-schema validation, the minimal safety boundary (sanitize → PII-redact → egress allow-list, from Batch 2), provider routing (tier→model), and a **real Google Gemini adapter** (`app/llm_gateway/providers/gemini.py`) — request conversion, system/user content, structured-output hint, usage extraction, timeout, bounded retry on retryable errors, error normalization. The SDK is **lazily imported** and confined to that one file (import-linter enforced); `get_gateway("gemini")` fails clearly without a key. The deterministic **FakeProvider** is the only provider used in tests/CI (U-3).
  - **Connectors (ADR-0008):** provider-agnostic `Connector` protocol + `ConnectorResult`/`Finding`/`SourceMeta` schemas, a concurrent scheduler with per-connector timeout/retry that degrades failures to `unavailable`, and **3 deterministic offline stub connectors** (government registry T1, hazard/flood T2, valuation T3) covering all 5 critical checklist items. Their sources are seeded by migration 0003 (app role keeps SELECT-only on `source`).
  - **Four-role pipeline (ADR-0007) + runner:** Planner (deterministic checklist scaffold) → Research (connectors → immutable attributed evidence) → Reasoning+Verification (deterministic claims linked to evidence + LLM candidate verdict + **insufficient-evidence gate** + safety downgrade) → Report (deterministic assembly into the domain `report_sections` + LLM executive summary). Provenance is first-class: verdict → claim → evidence → source.
  - **Run state machine (ADR-0014):** `report_run.status` transitions enforced (`RUN_TRANSITIONS`); each stage persists outputs + advances status in one transaction (crash-safe, resumable); cooperative cancellation; per-run token accounting + budget enforcement.
  - **Async worker:** Redis queue consumer + `process_one` (used by tests) + a **reaper** that requeues stalled runs using a Redis in-flight set (trusted org context; **no cross-tenant DB scan, no privileged role** at runtime).
  - **API ([11]):** `POST /decisions/{id}/runs` (202, **idempotent** via `Idempotency-Key`), `GET /runs/{id}`, `POST /runs/{id}/cancel`, `GET /runs/{id}/evidence|claims|report`, `POST /runs/{id}/stream-token` + `GET /runs/{id}/events` (**SSE**, replays persisted events then streams live), `POST /runs/{id}/report/share` + `DELETE /report-shares/{id}` + public `GET /r/{token}`, `POST/GET /runs/{id}/outcome`. RBAC + tenant RLS throughout.
  - **Cost:** token/cost accounting (`UsageAccumulator`, `estimate_cost_usd`) + per-run budget (`BudgetExceededError`).
  - **DB (migration 0003):** seed connector sources + **additive, SELECT-only, token-scoped RLS** policies on `report`/`report_share` (public share reads exactly one report via an `app.share_token` GUC; org isolation unchanged). Idempotent run creation via `INSERT … ON CONFLICT` in the store layer.
- **Related ADRs:** **0019** (new — P-1…P-8), 0007/0008/0009/0014/0015/0016/0018.
- **Architectural decisions (ADR-0019):** P-1 stage-atomic crash-safe/resumable runner; P-2 stub findings persisted directly as evidence (LLM extraction is M3); P-3 deterministic claims + LLM candidate verdict + insufficient-evidence gate (no fabrication); P-4 basic deterministic report + LLM summary (rich explainability M2.2); P-5 Gemini adapter lazily imported behind the gateway; P-6 token-scoped share RLS with no privileged runtime role; P-7 race-safe idempotency via ON CONFLICT (no SQLAlchemy in services); P-8 per-run token budget.
- **Bugs encountered (all fixed):** stale Redis queue jobs leaked across tests → added a per-test sync Redis flush in the integration conftest; mixing `asyncio.run` with the `TestClient` portal loop raised "Event loop is closed" → rewrote the E2E tests to run fully async in one loop via `httpx.AsyncClient`; `execute_run` returned `"failed"` for an already-terminal (cancelled) run → return the run's actual status when there is nothing to do; services could not annotate an `AsyncSession` param without importing SQLAlchemy (import-linter) → refactored the run guard to a session-free helper; several py3.10-vs-3.12 idiom + mypy strictness fixes (typed Redis returns, lazy SDK return type).
- **Lessons learned:** keep external calls out of DB transactions but make each stage's write+status-advance atomic — that single rule delivers both crash-safety and resumability for free; carry trusted tenant context in the queue/in-flight set so background maintenance never needs to bypass RLS; a lazy, function-level SDK import keeps a provider adapter isolated *and* the app importable without the SDK while import-linter still enforces the boundary.
- **Technical debt:** single-source stub connectors (no corroboration) + basic report — real HTTP connectors with SSRF/egress guard + LLM extraction are M3; Trust-**band** computation and rich LLM explainability are M2; `evidence.embedding`/recall is M2; report export/PDF, billing/admin, and the eval golden set are later; the real Gemini **network** path is unit-tested with an injected fake client only (no API key in this environment — the production adapter/config is correct but not exercised against live Gemini here).
- **Performance observations:** full suite (81 tests: unit + gemini-mock + integration/E2E) ~10s against local PostgreSQL + Redis; a fake-provider run completes in well under a second.
- **Verification performed:** ruff, ruff-format, mypy --strict (116 files), import-linter (**5 contracts KEPT**, incl. Google-SDK-only-in-`llm_gateway`), **pytest 81 passed vs real PostgreSQL + Redis**, Alembic upgrade→downgrade(base)→upgrade round-trip, eval-gate, `scripts/demo.py` full flow, worker + API startup smoke (health live/ready OK). Guardrails: **0** google imports outside the gateway, **0** local-AI deps, **0** secret-like strings, protected commits (e2c5a61/ff01be2/641f985/87c7276) intact. Same local env as prior milestones (Python 3.10 venv; local PostgreSQL 14 + `redis-server`; **no Docker/testcontainers**; **`uvicorn` and `google-genai` not installed locally** — the app is proven via the ASGI app in-process, and the Gemini adapter via an injected fake client; CI installs both and runs the same tests against service containers).
- **Follow-up work / next milestone:** **M2 — semantic recall (`evidence.embedding` + pgvector/HNSW), Trust-band computation, and LLM-authored explainability.** Then M3 — real connectors + the full safety/cost subsystems. **M2 is not started.**

### Frontend — Property Intelligence Web App
- **Date:** 2026-08-22
- **Status:** Completed (initial production frontend)
- **What was implemented:** A real, working **Next.js 14 (App Router) + TypeScript (strict) + Tailwind** frontend in `apps/web`, wired to the live FastAPI backend — replacing the M0.1 placeholder shell. Zero extra runtime dependencies (inline-SVG icons, CSS motion, an SVG/CSS "Decision Core" — no icon lib / three.js), so the build is fast and offline-safe.
  - **Design system:** dark "intelligence" + light "professional" themes via CSS-variable tokens; Inter / Instrument Serif / JetBrains Mono; a component library (`Button`, `Input`/`Field`, `Card`, `Badge`/`SourceBadge`, status badges, `Tabs`, `ConfidenceRing`, `MetricCard`, `Skeleton`/`EmptyState`/`ErrorState`/`InlineAlert`) plus domain components (verdict/decision/evidence/claim cards, run progress, report view) and the `DecisionCore` visualization. All motion honors `prefers-reduced-motion`; accessible focus/keyboard/ARIA.
  - **App:** marketing landing → signup/login → dashboard → create-decision wizard → **decision workspace** (Overview/Evidence/Claims/Report tabs) → run analysis with **live SSE progress** → verdict + evidence/claims (with provenance) + editorial report → share (public `/r/{token}`) + outcome capture. App shell with collapsible sidebar, topbar, org display, **⌘K command palette**, user menu, theme toggle; RBAC-aware UI (viewers can't run); polished loading/empty/error states throughout.
  - **API layer (`lib/api`):** typed client (Bearer + HttpOnly-refresh + CSRF, single-flight 401→refresh→retry, RFC-9457 error normalization, abort support) and per-resource modules + an SSE stream helper (stream-token flow). `AuthProvider`/`useAuth` (role/tenant from `/me`, backend stays authoritative); dependency-free `useQuery`/`useMutation` with polling to track runs to completion.
- **Backend change (justified, minimal):** added read-only **`GET /decisions/{id}/runs`** (the `run_service.list_runs` method existed but wasn't exposed) so the workspace can load a decision's latest run on reload; RLS-scoped, with a regression test (`test_list_runs_for_decision`). No other backend/security/RLS changes. Also: `apps/web/Dockerfile` + `docker-compose.yml` now bake `NEXT_PUBLIC_API_URL` at build; self-hosted Swagger from an earlier fix is unaffected.
- **Bugs encountered (all fixed):** the workspace showed the empty state after starting a run — root cause was the running `api` **container image predated** the new `GET /decisions/{id}/runs` endpoint (POST returned 202, GET returned **405**); fixed by rebuilding the api image. A benign SSR/client **hydration mismatch** in `DecisionCore` (float precision on node coordinates) → rounded the coordinates so server + client render identically.
- **Verified end-to-end in a real browser** against the live API (fake provider, deterministic): landing → signup → dashboard → wizard → workspace → **Run analysis → Complete → verdict "Buy with caution", Coverage 5/5, 100% completeness, Evidence 6, Claims 6** → full editorial report with source tiers (T1/T2/T3). Frontend `typecheck` + `lint` + `build` all clean (10 routes). Backend after the added endpoint + test: ruff / mypy --strict (117) / import-linter (5 kept) / **pytest 84 passed**.
- **Technical debt / limitations:** no automated component/E2E test suite yet (Vitest/Playwright) — verified via a browser walkthrough; global aggregate lists (all evidence/reports/sources/activity) and member-management UI have no backing API (shown as "soon", not faked); confidence **bands** are a later backend milestone (UI shows coverage + trust signals and says so); the real three.js Decision Core and richer marketing/motion are future polish. For local dev the compose override runs the API on the **fake** provider (no accidental Gemini spend) — set `gemini` for real analysis.

### M2/M3 increment (Trust bands, epistemics, safety, cost, eval) + premium redesign
- **Date:** 2026-08-25
- **Status:** Completed (partial M2/M3 — concrete, verifiable slices; remainder still planned in [milestone-plans.md](milestone-plans.md))
- **Backend (M2):** `app/trust/rubric.py` — deterministic **confidence-band rubric** (high/medium/low/insufficient) from coverage + source-tier quality + corroboration + conflicts (never model-chosen); wired into the pipeline and persisted to `report_run.confidence_band` (via `runs_repo.finalize`). **Epistemic labelling** in the report — each evidence item is FACT or INFERENCE, with an epistemics breakdown (fact/inference/conflict/unknown). Real **evaluation harness** (`app/eval/harness.py`) over a deterministic golden set asserting schema-compliance, verdict-consistency, evidence-coverage, hallucination, contradiction-handling, citation-correctness, and security (injection detection, trust-boundary, prompt-injection resistance) — **22 checks, 0 failures**; blocking exit code.
- **Backend (M3):** `app/safety/ssrf.py` — fail-closed **SSRF/egress guard** (http/https only; blocks localhost/loopback/private/link-local/reserved/cloud-metadata; resolves every address; `FetchPolicy` for M3 HTTP connectors). `app/safety/injection.py` — **trust boundary**: `wrap_untrusted` delimits external content as data + neutralizes injected delimiters; `detect_injection` flags overrides (output-schema validation at the gateway remains the hard control). **Tenant token budget + admission control** — `create_run` returns **402** once the org's cumulative tokens exhaust `DECISIONOS_TENANT_RUN_TOKEN_BUDGET` (replays allowed); `runs_repo.total_tokens_for_org` (RLS-scoped).
- **Frontend redesign ("Obsidian Intelligence"):** exact spec tokens (obsidian `#080807`, champagne `#E8C580`, jade/mint, champagne-tinted borders, raised/shadow tokens; warm-ivory light mode — **no blue**); an **atmospheric background** (faint champagne architectural grid + film grain + soft radial light at very low opacity); an **upgraded 3D Decision Intelligence Core** (multi-layer crystal + internal jade light + orbiting evidence nodes with haloes on thin arcs + floating dust + status states + pointer parallax; code-split, SSR-safe, SVG/reduced-motion fallback); a **Framer Motion** scroll system (reduced-motion aware); and a **long-form editorial landing** (hero "Know why / you should decide.", lifecycle, explainability with the FACT/INFERENCE/UNKNOWN/CONFLICT model, confidence bands, illustrative example, security, CTA).
- **Related ADRs:** 0010 (bands), 0009/0016 (gateway/safety), 0014 (runs). Rubric/eval/safety details are recorded here; formal ADRs for the rubric thresholds + safety subsystem are a follow-up.
- **Verification:** ruff, ruff-format, mypy --strict (**120 files**), import-linter (**5 kept**), eval-gate (**22 checks, 0 fail**), **pytest 102 passed** vs real PostgreSQL + Redis (unit rubric/SSRF/injection + integration band/epistemics/402-budget). Frontend typecheck + lint + build clean; **browser-verified** landing + auth on `#080807` with the WebGL core, 8 editorial sections, scroll reveals, **0 console errors**. Guardrails: 0 google imports outside the gateway, 0 secret-like strings, RLS/RBAC/auth unchanged.
- **What remains (honest):** M2 — full LLM-authored explainability + `evidence.embedding` pgvector/HNSW recall (needs the pgvector image; deferred per ADR-0018 in this offline env). M3 — real HTTP connectors (the SSRF guard + trust boundary are the substrate; real fetching/extraction + connector health are not built), full PII/NER, tenant quotas beyond the token budget, connector health monitoring, calibration loop. M4 — billing/Stripe (abstraction + mock only), PDF export, org/member UI, notifications, Vitest/Playwright suites (not added — this environment has no Playwright browsers), a11y/perf/security audits. These are documented, not faked.

### M4 increment — billing abstraction, plan quotas, member invites, PDF-via-print
- **Date:** 2026-08-27
- **Status:** Completed (M4 slice; remainder still open — see below)
- **Backend:** `app/billing` — provider-independent billing boundary: a plan catalog (**Free/Pro/Team/Enterprise** with token quotas + prices) and a `BillingProvider` protocol with a `MockBillingProvider` that **never fakes a successful payment** and reports itself *not configured* (a Stripe adapter slots in behind `get_billing_provider()` when `DECISIONOS_STRIPE_SECRET_KEY` is set). **Plan-based admission control**: `create_run` refuses (402) using the tighter of the org's plan quota and the config fallback (Enterprise = unlimited → config only). New endpoints `GET /billing` (plan + usage% + limits + provider state), `POST /billing/checkout` + `/billing/portal` (owner-only; honest mock responses). Services remain the DB boundary (no SQLAlchemy in services/API); RLS/RBAC unchanged.
- **Frontend:** a **Billing & usage** page (`/app/billing`) — current plan + a champagne token-usage meter, the four plan tiers with the current plan highlighted and owner-only upgrade actions, and an honest "development mode — no payment provider configured" banner. A **member-invite** form in Settings (owner-only → `POST /org/invites`, returns a copyable single-use link). **PDF export via print** — a print stylesheet renders the editorial report as a clean light document (browser "Save as PDF"); app chrome (sidebar/topbar/tabs/actions/outcome) is `data-print-hide`/`print:hidden` and the atmosphere/shadows drop out. Typed API client extended; no fabricated data.
- **Related ADRs:** the billing provider boundary + plan→quota decision are recorded here (formal ADR is a follow-up).
- **Verification:** ruff, ruff-format, mypy --strict (**126 files**), import-linter (**5 kept**), eval-gate (**22/0**), **pytest 105 passed** vs real PostgreSQL + Redis (billing plan/provider units + `GET /billing` + mock-checkout integration; existing 402-budget test still passes under plan-based limits). Frontend typecheck + lint + build clean (`/app/billing` route, 132kB). **Browser-verified** end-to-end: signup → `GET /billing` (plan Free, 200k limit, provider not-configured, 4 plans) → the Billing page renders the meter + tiers + dev banner with **0 console errors**. Guardrails: 0 google imports outside the gateway, 0 secret-like strings.
- **What remains (honest, unchanged from above):** live Stripe integration (only the abstraction + mock exist — no charges), real HTTP connectors + extraction/health, pgvector recall (offline env), full LLM explainability, full PII/NER, notifications/activity center, Vitest/Playwright suites (no Playwright browsers here), and formal a11y/perf audits.
