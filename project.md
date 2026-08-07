# DecisionOS — Project Handoff & Progress Log

> **Purpose of this file:** a single, self-contained context document. Hand it to any AI or person and they will understand *what DecisionOS is*, *what has been built/decided so far*, *where everything lives*, and *what to do next* — without needing the original chat history.
>
> **Keep this file updated** after every significant piece of work (new docs, code, decisions, changes). It is the project's source of truth for status.

- **Project:** DecisionOS
- **Tagline:** "The AI Operating System for Every Important Decision."
- **Location:** `/home/test/DecisionOS/`
- **Current phase:** Design / Blueprint (⚠️ **no application code written yet — design only**)
- **Authoritative design:** **V2 Lean Blueprint** in [`docs-v2/`](docs-v2/). The original V1 blueprint in [`docs/`](docs/) is kept for reference and migration context only.
- **Last updated:** 2026-08-07

---

## 1. What DecisionOS Is (one paragraph)

DecisionOS is an AI-powered **Decision Intelligence Platform** for high-stakes decisions (e.g. "Should I buy this property / invest in this startup / open a restaurant here?"). Unlike a chatbot or search engine, it does not just answer — it **researches hundreds of trusted sources, verifies evidence, reasons across it, and returns a transparent, evidence-backed recommendation with a confidence score and a full audit trail.** It is built as a **modular platform**: **Property Intelligence** is the first module, and any decision domain (business, agriculture, solar, healthcare, logistics, insurance, construction, finance, government) plugs in as a new module without changing the core.

---

## 2. Current Status

| Item | Status |
|------|--------|
| Vision & product design | ✅ Complete (documented) |
| Technical architecture | ✅ Complete (documented) |
| AI / multi-agent design | ✅ Complete (documented) |
| Data / API / frontend design | ✅ Complete (documented) |
| DevOps / security design | ✅ Complete (documented) |
| Development plan (milestones/sprints) | ✅ Complete (documented) |
| Application code | ❌ Not started (design phase only) |
| Repository scaffolding | ❌ Not started |
| Infrastructure provisioned | ❌ Not started |

**Next logical step:** resolve the P0 open decisions (§6), then scaffold the monorepo per `docs/12-folder-structure.md` and begin Sprint 0.1 in `docs/11-development-plan.md`.

---

## 3. What Has Been Produced (the blueprint)

A complete **13-part technical blueprint** (design-only, no code) lives in [`docs/`](docs/). Read them in this order:

| # | File | What it covers |
|---|------|----------------|
| — | [docs/00-README.md](docs/00-README.md) | Index, foundational defaults, **consolidated open decisions** |
| 1 | [docs/01-vision.md](docs/01-vision.md) | Mission, market, personas, competition, business model, pricing, roadmap |
| 2 | [docs/02-prd.md](docs/02-prd.md) | Features, workflows, user stories + acceptance criteria, permissions, edge/failure states, NFRs |
| 3 | [docs/03-software-architecture.md](docs/03-software-architecture.md) | Layered architecture, services, Mermaid diagrams, module plugin contract |
| 4 | [docs/04-ai-architecture.md](docs/04-ai-architecture.md) | Multi-agent system: every agent's I/O, prompts, failure recovery, parallel execution |
| 5 | [docs/05-knowledge-graph.md](docs/05-knowledge-graph.md) | Entities, relationships, evidence, confidence, versioning, provenance |
| 6 | [docs/06-database-design.md](docs/06-database-design.md) | PostgreSQL ER diagram, indexes, RLS, soft-delete, audit |
| 7 | [docs/07-api-spec.md](docs/07-api-spec.md) | REST surface, async run flow, SSE, OpenAPI 3.1 excerpt |
| 8 | [docs/08-frontend.md](docs/08-frontend.md) | Every screen, design tokens, dark mode, mobile, accessibility |
| 9 | [docs/09-devops.md](docs/09-devops.md) | Docker, CI/CD, Kubernetes, AWS, observability, backups/DR |
| 10 | [docs/10-security.md](docs/10-security.md) | RBAC, JWT/OAuth2, encryption, prompt-injection defense, STRIDE |
| 11 | [docs/11-development-plan.md](docs/11-development-plan.md) | Milestones → sprints with objectives, tasks, deliverables, acceptance criteria |
| 12 | [docs/12-folder-structure.md](docs/12-folder-structure.md) | Ideal monorepo layout + boundary rules |
| 13 | [docs/13-coding-standards.md](docs/13-coding-standards.md) | Python, FastAPI, React, TypeScript, testing, git conventions |

---

## 4. Architecture at a Glance

**Layers:** Frontend → API/Backend → AI Layer (multi-agent) → Research Layer (connectors) → Knowledge Layer (graph + evidence + vector) → Storage → Infrastructure.

**Decision run pipeline:**
`Planner → parallel Research Agents (legal, weather, maps, satellite, finance, news, court) → Fact Checker → Reasoning Agent → Reviewer (bounded re-plan loop) → Report Writer → (optional human review gate) → published result`, streamed live to the user via SSE.

**Core rule:** *no claim without evidence, no evidence without provenance.* Every recommendation is traceable and carries a confidence score.

**Modularity:** the core is domain-agnostic. A "Decision Module" registers its intake schema, entities, agents, scoring, and report template via a **module SDK** — adding a new domain requires **no core changes**.

---

## 5. Chosen Technology Defaults

> These are recommended defaults selected so implementation isn't blocked. All are revisitable (see §6). Rationale is in [docs/00-README.md](docs/00-README.md).

| Area | Choice |
|------|--------|
| Backend | Python 3.12 + FastAPI (async, typed) |
| Frontend | Next.js 15 (App Router) + React 19 + TypeScript + Tailwind |
| Primary DB | PostgreSQL 16 (+ `pgvector`) |
| Graph | Postgres + Apache AGE early → Neo4j at scale (behind a repository interface) |
| Cache / Queue | Redis 7 + Celery (evaluate Temporal for long runs) |
| Object storage | S3 (MinIO in dev) |
| LLM strategy | Model-agnostic **LLM/Tool Gateway**; strong model for reasoning, cheap model for extraction |
| Agent orchestration | LangGraph for the agent graph, executed on Celery |
| Auth | JWT access + rotating refresh, OAuth2/OIDC SSO, Argon2id, MFA |
| Tenancy | Shared DB + Row-Level Security (RLS); schema-per-tenant for enterprise |
| Infra | Docker → Kubernetes (EKS) on AWS; Terraform IaC |
| Repo | Monorepo (Turborepo + pnpm for JS, uv for Python) |

---

## 6. Open Decisions to Resolve Before Coding

> Full ranked list at the bottom of [docs/00-README.md](docs/00-README.md). The **P0** items should be settled before Sprint 1.

| Pri | Decision | Recommended default |
|-----|----------|---------------------|
| P0 | Graph store (Postgres+AGE vs Neo4j) | Start with AGE behind an abstraction |
| P0 | Agent orchestration runtime (Celery vs Temporal vs LangGraph) | LangGraph flow on Celery; revisit Temporal at scale |
| P0 | LLM provider posture (single vs multi-vendor) | Multi-vendor gateway from day 1 |
| P0 | Tenancy isolation (shared-RLS vs schema/DB-per-tenant) | Shared + RLS now; schema-per-tenant for enterprise |
| P1 | Evidence licensing / source ToS | Legal review per source; store license metadata on every evidence row |
| P1 | Confidence model (heuristic vs learned) | Transparent heuristic now; log data to calibrate later |
| P1 | Sync vs async runs | Async job + SSE stream (no long-blocking requests) |
| P1 | Human-in-the-loop gate for high-stakes | Configurable per module; default review on high-impact |
| P2 | Real-time collaboration (CRDT vs LWW) | LWW + presence first |
| P2 | Billing engine | Stripe + usage metering |
| P2 | Mobile (PWA vs React Native) | Responsive PWA first |

---

## 7. Important Notes / Caveats

- **Design-only:** nothing here is running code. The blueprint is the deliverable so far.
- **Placeholder numbers:** market/TAM and pricing figures in [docs/01-vision.md](docs/01-vision.md) are **directional placeholders**, not verified — a funded business plan must substitute researched, sourced figures.
- **Advisory, not executing:** DecisionOS gives decision *support*; by design it never executes financial transactions/trades/transfers and is not licensed legal or financial advice.
- **Security posture:** all external/fetched content is treated as untrusted *data*, never instructions (prompt-injection defense) — see [docs/10-security.md](docs/10-security.md).
- **Separate project:** DecisionOS is standalone and unrelated to the `price_tracker` project that the tooling environment was originally pointed at.

---

## 8. How to Continue (for the next AI or developer)

1. **Read** `docs/00-README.md` first, then the numbered docs in order.
2. **Resolve** the P0 open decisions in §6 (record each as an ADR in `docs/adr/`).
3. **Scaffold** the monorepo exactly as specified in `docs/12-folder-structure.md`.
4. **Execute** `docs/11-development-plan.md` starting at Sprint 0.1 (repo + CI/CD + infra skeleton), then 0.2 (auth/tenancy), then M1 (core engine MVP — one Property decision end-to-end).
5. **Follow** `docs/13-coding-standards.md` for all code (typed, tested, evidence-linked, gateway-only LLM access).
6. **Update this file** (`project.md`) whenever you complete work, make a decision, or change direction, so the handoff stays accurate.

---

## 9. Change Log

| Date | Change |
|------|--------|
| 2026-08-07 | Created the full 13-part technical blueprint in `docs/` (design phase). Created this handoff file. No code yet. |
| 2026-08-07 | Began M0 build (root scaffold files, git init) then paused it on request. |
| 2026-08-07 | Performed two architecture reviews (contradiction audit + strategic simplification review). |
| 2026-08-07 | Produced the **V2 Lean Blueprint** (18 docs in `docs-v2/`), now the authoritative design: 4-role AI pipeline, modular monolith (`api`+`worker`), Postgres+JSONB+pgvector (no graph), confidence bands, and first-class Trust/Explainability/Evaluation/Outcome/Safety/Cost subsystems, with a migration path preserved. Property-only scope. Still no application code. |
| 2026-08-07 | Produced the **pre-implementation (Sprint 0) engineering package** in `docs-v2/`: `founder-decision-pack.md`, `adr/` (15 ADRs + index), `decision-quality-specification.md`, `blueprint-freeze.md` (architecture frozen at **v2.0.0**, change-management process defined), `sprint-0.md` (task breakdown, DoD, risk register, ~95 pts), and `engineering-readiness-review.md` (**GO** for Sprint 0; overall 4.0/5). Open questions OQ-1..7 tracked in the freeze. Still no application code. |
