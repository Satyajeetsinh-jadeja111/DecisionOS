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
