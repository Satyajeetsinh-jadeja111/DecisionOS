# Sprint 0 — Foundations (DecisionOS V2)

> **Goal:** stand up the skeleton on which every later feature is built — repo, environments, the two runtimes, auth + tenancy, data init, background worker plumbing, testing, and CI/CD — with **no product features yet**. Exit: a logged-in user sees an empty dashboard in a deployed environment, and tenant isolation is proven by an automated test.
>
> **Scope note:** Sprint 0 corresponds to milestone **M0** ([14-roadmap](14-roadmap.md)). It deliberately builds *plumbing*, not the pipeline (that's M1). Estimates are relative points (1 pt ≈ half a day for one engineer); a 2-engineer team should fit this in ~2 weeks.

## Legend
- **Est:** story points · **Dep:** task dependencies · **DoD** applies to every task (see §Global DoD).

---

## Track A — Repository & Project Setup

| ID | Task | Est | Dep | Acceptance criteria |
|----|------|-----|-----|---------------------|
| A1 | Initialize monorepo per [15-folder-structure](15-folder-structure.md): `app/` (Python), `apps/web/`, `infra/`, `tests/`, `eval_data/` | 2 | — | Structure matches the doc; boundary README in each package |
| A2 | Python project config (`pyproject.toml`, deps, `uv`), Python **3.12** pinned | 2 | A1 | `uv` install works; version pinned in CI matrix |
| A3 | Frontend project config (Next.js + TS + Tailwind + Radix) | 2 | A1 | `npm run dev` serves a blank authed-shell page |
| A4 | Root docs: `README`, `CONTRIBUTING`, link to freeze + ADRs | 1 | A1 | New-dev "getting started" works end-to-end |

## Track B — Configuration Management

| ID | Task | Est | Dep | Acceptance criteria |
|----|------|-----|-----|---------------------|
| B1 | Typed settings via `pydantic-settings`; `DECISIONOS_`-prefixed env; `.env.example` | 2 | A2 | Settings load from env; missing required var fails fast with a clear error |
| B2 | Secret management convention (local `.env`; prod = managed secret store); nothing secret in code/images | 1 | B1 | Doc + lint/secret-scan proves no secrets committed |

## Track C — Docker & Dev Environment

| ID | Task | Est | Dep | Acceptance criteria |
|----|------|-----|-----|---------------------|
| C1 | `Dockerfile` (one image, two entrypoints: api/worker), multi-stage, non-root | 3 | A2 | Image builds; runs as non-root; healthcheck passes |
| C2 | `docker-compose.yml`: api, worker, web, db (pgvector image), redis, minio ([ADR-0012](adr/0012-docker-compose.md)) | 3 | C1,B1 | `docker compose up` brings up all services healthy |
| C3 | Makefile / task runner (`up/down/test/lint/fmt/migrate`) | 1 | C2 | Each target works |

## Track D — Database Initialization

| ID | Task | Est | Dep | Acceptance criteria |
|----|------|-----|-----|---------------------|
| D1 | Alembic setup; async SQLAlchemy engine in `store` | 2 | B1,C2 | `make migrate` applies migrations |
| D2 | Enable `pgvector`; create the **core** tables needed for Sprint 0 (org, user, membership, auth_session, auth_identity, invitation, audit_log) per [05](05-data-model.md) | 3 | D1 | Tables created; matches the data model |
| D3 | **Non-privileged app DB role** + **RLS policies** on tenant tables; `store` sets `app.current_org` | 3 | D2 | App connects as non-owner; RLS active |
| D4 | Seed/fixtures for local dev (a demo org + user) | 1 | D2 | `make seed` creates a usable login |

## Track E — Authentication Skeleton

| ID | Task | Est | Dep | Acceptance criteria |
|----|------|-----|-----|---------------------|
| E1 | Signup/login (email+password, **Argon2id**), JWT access + rotating refresh in `auth_session` with reuse detection ([08](08-safety-and-security.md)) | 5 | D2,B1 | Login returns tokens; replayed refresh revokes the session family |
| E2 | OAuth/OIDC sign-in stub (one provider) writing `auth_identity` | 3 | E1 | OAuth flow creates/links a user |
| E3 | Minimal RBAC (Owner/Member/Viewer) enforced **server-side** | 3 | E1,D3 | Viewer blocked from write endpoints (server-side, not just UI) |
| E4 | Org creation + member invite (`invitation`) + accept | 3 | E1 | Invite → accept → membership created |

## Track F — Redis & Background Worker Plumbing

| ID | Task | Est | Dep | Acceptance criteria |
|----|------|-----|-----|---------------------|
| F1 | Redis client wiring (cache, rate-limit bucket, queue) ([ADR-0013](adr/0013-redis.md)) | 2 | C2,B1 | Redis reachable; a rate-limit counter works |
| F2 | `worker` runtime: consume a Redis queue; **no-op job** end-to-end | 3 | C1,F1 | Enqueue from api → worker processes a demo job |
| F3 | Run **state-machine scaffold** (status/stage/checkpoint) + reaper stub ([ADR-0014](adr/0014-orchestration.md)); *no pipeline yet* | 3 | F2,D1 | A demo "run" transitions states; reaper requeues a stuck demo job |
| F4 | **RLS-in-worker**: worker sets `app.current_org` per task from job payload | 2 | F2,D3 | Worker DB writes are tenant-scoped |

## Track G — Health, Logging, Observability

| ID | Task | Est | Dep | Acceptance criteria |
|----|------|-----|-----|---------------------|
| G1 | Health endpoints: `/v1/health/live` (process) + `/v1/health/ready` (checks DB + Redis) | 2 | E1,F1 | Ready returns 200 only when DB+Redis reachable (honest) |
| G2 | Structured JSON logging with `run_id`/`org_id` correlation; PII-scrubbed | 2 | B1 | Logs are JSON with correlation IDs |
| G3 | Error tracking + OpenTelemetry tracing baseline (api→worker) | 2 | G2 | A traced request spans api and worker; errors captured |
| G4 | Request-ID + rate-limit middleware | 2 | F1 | Every response carries a request id; limits enforced |

## Track H — Testing Framework

| ID | Task | Est | Dep | Acceptance criteria |
|----|------|-----|-----|---------------------|
| H1 | `pytest` + `pytest-asyncio`; ephemeral Postgres (testcontainers) for integration | 3 | D1 | `make test` runs unit + integration green |
| H2 | **Tenant-isolation test**: a worker task and an api request cannot cross tenants (RLS proof) | 3 | D3,F4,E3 | Test fails if RLS/org-context is removed |
| H3 | Frontend test setup (Vitest + RTL) + a Playwright smoke test (login → dashboard) | 3 | A3,E1 | Smoke test green |
| H4 | **Eval-gate placeholder** in CI (runs an empty golden-set harness that will fill in M2) | 2 | H1 | CI has an `eval` stage that passes trivially now, wired to block later |

## Track I — CI/CD, Linting, Formatting, Pre-commit

| ID | Task | Est | Dep | Acceptance criteria |
|----|------|-----|-----|---------------------|
| I1 | `ruff` (lint+format) + `mypy --strict` (py); `eslint` + `tsc` (web) | 2 | A2,A3 | `make lint` and typecheck clean |
| I2 | **Import-linter** boundary rules ([15 §15.5](15-folder-structure.md)); gateway/store lint rules | 3 | A1 | A deliberate boundary violation fails lint |
| I3 | Pre-commit hooks (lint, format, secret scan, conventional-commit check) | 2 | I1 | Bad commit is blocked locally |
| I4 | GitHub Actions: lint → typecheck → test → eval-gate → scans (deps/secrets/image) → build → deploy preview → deploy prod on main ([13 §13.5](13-devops.md)) | 5 | C1,H1,I1 | PR runs full pipeline; main deploys to a live environment |
| I5 | Alembic migration step in CI (forward-only) + tested rollback | 2 | D1,I4 | Migrations run in CI before deploy |

## Track J — Documentation

| ID | Task | Est | Dep | Acceptance criteria |
|----|------|-----|-----|---------------------|
| J1 | Per-package `README`s (purpose, boundaries) | 2 | A1 | Each package documents its responsibility |
| J2 | "Getting started" + local-dev + deploy runbook | 2 | C2,I4 | A new engineer is productive in < 1 hour |
| J3 | ADR + freeze links surfaced from root README; change-process pointer | 1 | A4 | Discoverable from the repo root |

---

## Global Definition of Done
A task is done when: code + config merged behind green CI (lint + typecheck + tests + eval-gate + scans); **typed**; **documented** (README/docstrings); **observable** where relevant (`run_id`/`org_id` logs); **secure** (authz + RLS + input validation, no secrets); **accessible** (AA) for any UI; reviewed via PR; and — for anything touching tenancy — covered by the isolation test (H2).

## Sprint 0 exit / acceptance criteria
- [ ] `docker compose up` runs the full stack locally; `make test` green.
- [ ] CI pipeline runs on every PR; `main` deploys to a live environment.
- [ ] A user can **sign up, log in (incl. OAuth stub), create an org, invite a member**.
- [ ] **RBAC** enforced server-side (Viewer cannot write).
- [ ] **Tenant isolation proven** by an automated test covering both an api request and a worker task (H2).
- [ ] `worker` consumes jobs; the run **state-machine + reaper** work on a demo job (no real pipeline yet).
- [ ] Health/ready endpoints honest; structured logs + tracing across api↔worker.
- [ ] Boundary rules (import-linter, gateway/store) enforced in CI.
- [ ] Eval-gate stage present in CI (wired to block from M2).
- [ ] A logged-in user sees an **empty dashboard** in the deployed environment.

## Total estimate
~**95 points** across 10 tracks. For a 2-engineer team at ~10 pts/engineer/week, ≈ **2 weeks** (some parallelization across tracks A–D vs E–I). A solo engineer should plan ~3 weeks.

## Dependencies (critical path)
`A1 → A2 → C1 → C2 → D1 → D2 → D3 → E1 → {E3, H2}` and `C2 → F1 → F2 → F3/F4 → H2`. Auth (E1) and DB/RLS (D2/D3) gate most of the sprint; start them early. Web (A3/H3) parallelizes independently.

## Risk register (Sprint 0)
| ID | Risk | Likelihood | Impact | Mitigation |
|----|------|-----------|--------|------------|
| R1 | RLS misconfigured → silent cross-tenant leak | Med | **Critical** | Non-privileged role + H2 isolation test as a hard gate; review by two engineers |
| R2 | Refresh-token rotation/reuse bugs (auth security) | Med | High | Follow a known pattern; targeted tests for reuse detection |
| R3 | CI/CD + preview environments eat more time than estimated | High | Med | Time-box; start I4 early; use a PaaS to minimize setup |
| R4 | Docker/local-env friction slows onboarding | Med | Med | Compose + Makefile + runbook (J2); test on a clean machine |
| R5 | pgvector image / extension setup issues | Low | Med | Use the official `pgvector/pgvector` image; verify in D2 |
| R6 | Over-building Sprint 0 (adding pipeline early) | Med | Med | Freeze scope to plumbing; pipeline is M1, not here |
| R7 | Managed-cloud vendor undecided (OQ-4) blocks prod deploy | Med | Med | Decide OQ-4 in week 1; local + CI proceed regardless |
| R8 | Boundary rules bikeshedding | Low | Low | Adopt [15 §15.5](15-folder-structure.md) as-is; refine later via ADR |

---
### Why / Alternatives / Trade-offs / Migration
- **Why plumbing-only:** a stable foundation (auth, tenancy, CI, worker) de-risks every later feature; building features on shaky foundations is the expensive mistake.
- **Alternatives:** jump straight to the pipeline (M1) — rejected: without tenancy/auth/CI, M1 work is unsafe and unshippable.
- **Trade-offs:** no user-visible product value at the end of Sprint 0 (only an empty, deployed, secure shell) — acceptable and expected.
- **Migration:** everything here (containers, state-machine, RLS, CI) is designed to carry into Beta/Enterprise unchanged or additively ([17](17-migration-path.md)).
