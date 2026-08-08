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

### Planned (next)
- M0.2 (Auth & Tenancy): DB schema + Alembic, JWT/refresh/OAuth, RBAC, RLS in
  api + worker with an automated cross-tenant isolation test.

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
