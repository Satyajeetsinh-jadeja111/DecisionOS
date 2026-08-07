# 11 — Development Plan

## 11.1 Approach
- **Milestone-based**, 2-week sprints, trunk-based development behind feature flags.
- **Vertical slices:** each milestone ships something a user can actually run end-to-end.
- **Definition of Done (global):** tested (unit+integration), documented, observable (traces/metrics), secure (authz + validation), accessible (AA), and behind a flag if risky.

## 11.2 Milestone Overview

```mermaid
gantt
    title DecisionOS Milestones
    dateFormat  YYYY-MM-DD
    section Foundation
    M0 Foundations          :m0, 2026-08-11, 14d
    M1 Core Engine MVP      :m1, after m0, 28d
    section Product
    M2 Depth & Collaboration:m2, after m1, 28d
    M3 Billing, API, Simulate:m3, after m2, 28d
    section Scale
    M4 2nd/3rd Modules + SDK :m4, after m3, 42d
    M5 Enterprise & Hardening:m5, after m4, 42d
```

## 11.3 Milestones

| Milestone | Goal | Exit criteria |
|-----------|------|---------------|
| **M0 Foundations** | Repo, CI/CD, infra skeleton, auth | A logged-in user sees an empty dashboard in staging |
| **M1 Core Engine MVP** | One Property decision end-to-end | User runs a decision → evidence + verdict + confidence + report |
| **M2 Depth & Collaboration** | Deep multi-agent research + teams | Parallel agents, evidence explorer, comments, timeline |
| **M3 Billing, API, Simulation** | Monetize + programmatic + what-if | Stripe live, public API v1, simulations |
| **M4 Modules + SDK** | Prove modularity | 2nd & 3rd modules shipped via SDK, no core changes |
| **M5 Enterprise & Hardening** | Sell to enterprise | SSO, audit, RBAC depth, VPC option, calibrated confidence, SLA |

## 11.4 Sprint Breakdown (M0–M3 detailed; M4–M5 outlined)

> Each sprint: **Objectives · Tasks · Deliverables · Dependencies · Acceptance Criteria**.

### Sprint 0.1 — Repo & Infra Skeleton
- **Objectives:** monorepo, CI/CD, base infra, observability baseline.
- **Tasks:** monorepo scaffolding; Docker/Compose; GitHub Actions (lint/test/build); Terraform for staging (VPC, RDS, Redis, S3, EKS); OTel wiring; secrets manager.
- **Deliverables:** green CI, deployable empty `api`/`web` to staging.
- **Dependencies:** cloud accounts, org decisions P0 resolved.
- **AC:** a commit to main deploys to staging automatically; traces visible.

### Sprint 0.2 — Identity & Tenancy
- **Objectives:** auth, orgs, RBAC, RLS.
- **Tasks:** signup/login, JWT + refresh rotation, OAuth stub, orgs/memberships, RBAC middleware, Postgres RLS, audit-log scaffold.
- **Deliverables:** working auth + org management; permission matrix enforced server-side.
- **Dependencies:** Sprint 0.1.
- **AC:** Viewer cannot mutate; cross-tenant access returns 403; actions audited.

### Sprint 1.1 — Data Model & Module Framework
- **Objectives:** core schema + module plugin contract.
- **Tasks:** Alembic migrations for all core tables; module registry; Property module intake schema; connector interface; LLM/Tool Gateway (thin, multi-provider).
- **Deliverables:** create a Decision (Property) via API + UI intake.
- **Dependencies:** Sprint 0.2.
- **AC:** decision persists with validated inputs; module discoverable via `/modules`.

### Sprint 1.2 — Minimal Run Pipeline (shallow)
- **Objectives:** end-to-end run with 2–3 sources.
- **Tasks:** orchestrator + Celery; Planner (basic); 2–3 research agents; evidence write; simple reasoning; confidence heuristic; basic report; SSE progress.
- **Deliverables:** a shallow Property decision returns verdict + confidence + report.
- **Dependencies:** Sprint 1.1.
- **AC:** every claim links to evidence; source failure degrades gracefully; no fabricated verdict on empty evidence.

### Sprint 1.3 — Report, Evidence Explorer, Export
- **Objectives:** make results trustworthy & usable.
- **Tasks:** Evidence Explorer UI; reasoning view; report renderer + PDF/MD export; share link (revocable); disclaimers.
- **Deliverables:** shareable, exportable report with clickable citations.
- **Dependencies:** Sprint 1.2.
- **AC:** citation → evidence works; export preserves sources/confidence; share link revocable.

### Sprint 2.1 — Deep Multi-Agent Research
- **Objectives:** parallelism, fact-checking, reviewer loop.
- **Tasks:** full agent set (legal/weather/maps/satellite/finance/news/court); Fact Checker; Reviewer re-plan loop (bounded); parallel execution; budgets/timeouts; per-run cost accounting.
- **Deliverables:** deep runs with corroboration & conflict surfacing.
- **Dependencies:** Sprint 1.2.
- **AC:** conflicts surfaced not hidden; re-plan bounded; cost/tokens recorded per run.

### Sprint 2.2 — Maps, Timeline, Memory
- **Objectives:** geospatial + history + reuse.
- **Tasks:** Maps view + risk overlays; timeline/history with diffs; Memory Agent + vector index reuse; KG (AGE) population.
- **Deliverables:** map-linked evidence; run history diff; evidence reuse.
- **Dependencies:** Sprint 2.1.
- **AC:** past runs reproducible; reused evidence respects freshness + tenancy.

### Sprint 2.3 — Collaboration
- **Objectives:** teams working together.
- **Tasks:** invites, comments/mentions, activity feed, presence, notifications (email/in-app).
- **Deliverables:** team collaboration on decisions.
- **Dependencies:** Sprint 0.2, 1.3.
- **AC:** mentions notify; permissions respected in sharing.

### Sprint 3.1 — Billing & Metering
- **Objectives:** monetization.
- **Tasks:** Stripe integration; plans/quotas; usage events; dunning; billing UI + portal.
- **Deliverables:** users subscribe; quotas enforced; runs metered.
- **Dependencies:** Sprint 0.2.
- **AC:** over-quota blocks new runs with upgrade path; system-failure runs don't consume credits.

### Sprint 3.2 — Public API & Keys
- **Objectives:** programmatic access.
- **Tasks:** API keys + scopes; rate limiting; OpenAPI publish; webhooks (`run.completed`).
- **Deliverables:** partners can run decisions via API.
- **Dependencies:** Sprint 1.2, 3.1.
- **AC:** scoped keys enforced; rate limits headers correct; webhook signed + retried.

### Sprint 3.3 — Simulation
- **Objectives:** what-if analysis.
- **Tasks:** Simulation Agent; clone-and-modify run; delta/diff view; reuse unaffected evidence.
- **Deliverables:** simulate a decision and see the diff.
- **Dependencies:** Sprint 2.1.
- **AC:** only affected branches re-run; verdict/confidence diff shown.

### M4 — Modules + SDK (outlined)
Module SDK & docs; ship **Business Intelligence** and **Agriculture/Solar** modules using only the SDK (proves "no core changes"); connector marketplace beta. **AC:** a new module is added without modifying core services.

### M5 — Enterprise & Hardening (outlined)
SSO/SAML, fine-grained RBAC (OPA), audit export, VPC/on-prem option, calibrated confidence model, pen-test + SOC2 readiness, SLA & DR game-days. **AC:** enterprise checklist met; DR RTO/RPO validated.

## 11.5 Cross-Cutting Tracks (every sprint)
Testing, observability, security review, docs, and accessibility are **not** separate sprints — they are part of Definition of Done for each ticket.

## 11.6 Risks & Mitigations
| Risk | Mitigation |
|------|-----------|
| Data-source licensing/ToS | Legal review per source; license metadata; disable non-compliant sources |
| LLM cost blowout | Budgets, model routing, caching, cost dashboards |
| Hallucination/trust failure | Evidence-linking enforced, fact-check, spot-audit guardrail metric |
| Scope creep across modules | Strict module SDK boundary; core stays domain-agnostic |
| Long-run reliability | Checkpointing; consider Temporal; graceful partials |
