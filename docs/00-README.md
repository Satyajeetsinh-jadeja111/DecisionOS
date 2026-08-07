> # ⚠️ SUPERSEDED — V1 ARCHIVE (DO NOT BUILD FROM THIS)
> This is the **original V1 (platform-first) blueprint**. It has been **superseded by the frozen V2 Lean architecture** in [`../docs-v2/`](../docs-v2/00-README.md) (see [`../docs-v2/blueprint-freeze.md`](../docs-v2/blueprint-freeze.md)).
>
> These documents are retained **only as historical/migration reference**. They are **not authoritative** and describe an **obsolete layout** (`services/`, `packages/`, `modules/`, a knowledge graph, a multi-agent runtime, a module SDK) that V2 deliberately replaces. **Do not implement anything from this folder.** For all current design, product scope, and build guidance, use [`../docs-v2/`](../docs-v2/00-README.md).

---

# DecisionOS — Technical Blueprint (V1 — superseded)

> **The AI Operating System for Every Important Decision.**

DecisionOS is an AI-powered **Decision Intelligence Platform**. It does not answer questions — it *researches, verifies, reasons, and explains WHY*, then produces a transparent, evidence-backed recommendation with a confidence score and a full audit trail.

Property Intelligence is the **first module**. The platform is architected so that any decision domain (business, agriculture, solar, healthcare, logistics, insurance, construction, finance, government) plugs in as a **Decision Module** without core changes.

---

## Document Index

| # | Document | Purpose |
|---|----------|---------|
| 1 | [Vision](01-vision.md) | Mission, market, personas, business model, roadmap |
| 2 | [Product Requirements (PRD)](02-prd.md) | Features, workflows, user stories, acceptance criteria, NFRs |
| 3 | [Software Architecture](03-software-architecture.md) | Layered system design, services, diagrams |
| 4 | [AI Architecture](04-ai-architecture.md) | Multi-agent system, orchestration, prompts, recovery |
| 5 | [Knowledge Graph](05-knowledge-graph.md) | Entities, relationships, evidence, confidence, versioning |
| 6 | [Database Design](06-database-design.md) | PostgreSQL ER model, indexes, audit, soft-delete |
| 7 | [API Specification](07-api-spec.md) | REST surface + OpenAPI |
| 8 | [Frontend](08-frontend.md) | Every screen, design system, dark mode, a11y, mobile |
| 9 | [DevOps](09-devops.md) | Docker, CI/CD, K8s, AWS, observability, DR |
| 10 | [Security](10-security.md) | RBAC, JWT/OAuth2, encryption, prompt-injection defense |
| 11 | [Development Plan](11-development-plan.md) | Milestones → sprints with acceptance criteria |
| 12 | [Folder Structure](12-folder-structure.md) | Ideal monorepo layout |
| 13 | [Coding Standards](13-coding-standards.md) | Python, FastAPI, React, TS, testing, git |

---

## Foundational Assumptions (Recommended Defaults)

These are chosen so implementation is not blocked. Each can be revisited — see the **Open Architectural Decisions** at the end of this file and in [Development Plan](11-development-plan.md).

| Area | Default | Rationale |
|------|---------|-----------|
| Backend | **Python 3.12 + FastAPI** | Async, typed, fastest AI/ML ecosystem fit |
| Frontend | **Next.js 15 (App Router) + React 19 + TypeScript** | SSR/streaming, best-in-class DX |
| Primary DB | **PostgreSQL 16** (+ `pgvector`) | Relational + vector in one engine early |
| Graph | **Property graph in Postgres (AGE) → Neo4j at scale** | Avoid premature ops burden |
| Cache/Queue | **Redis 7 + Celery** (→ evaluate Temporal for long agent runs) | Standard, batteries-included |
| Object store | **S3** (MinIO in dev) | Evidence artifacts, reports |
| LLM strategy | **Model-agnostic gateway**, default Claude (reasoning) + smaller model (extraction) | Avoid single-vendor lock |
| Auth | **JWT access + rotating refresh, OAuth2/OIDC SSO** | Standard SaaS auth |
| Tenancy | **Shared DB, row-level tenant isolation (RLS)** → schema-per-tenant for enterprise | Cost-efficient start |
| Deploy | **Docker → Kubernetes (EKS)** on **AWS** | Portable, scalable |
| Infra as Code | **Terraform** | Reproducible environments |

---

## Reading Order

1. Start with **Vision** and **PRD** to align on *what* and *why*.
2. Read **Software Architecture** → **AI Architecture** → **Knowledge Graph** for the *how*.
3. **Database**, **API**, **Frontend** are the buildable contracts.
4. **DevOps**, **Security**, **Dev Plan**, **Folder Structure**, **Coding Standards** are execution.

---

## Open Architectural Decisions (Prioritized)

> Full rationale for each is in the relevant document; consolidated and ranked here. **P0 = resolve before Sprint 1.**

| Pri | Decision | Options | Recommended Default |
|-----|----------|---------|---------------------|
| P0 | **Graph store** | Postgres+AGE vs Neo4j vs no graph (JSONB) | Start Postgres+AGE; abstract behind a repository interface |
| P0 | **Agent orchestration runtime** | Celery vs Temporal vs LangGraph-on-Celery | LangGraph for agent flow, Celery for execution; revisit Temporal at scale |
| P0 | **LLM provider posture** | Single vendor vs multi-vendor gateway | Multi-vendor gateway from day 1 (thin) |
| P0 | **Tenancy isolation** | Shared-RLS vs schema-per-tenant vs DB-per-tenant | Shared + RLS; schema-per-tenant for enterprise tier |
| P1 | **Evidence licensing/ToS** | Which external data sources are legally redistributable | Legal review per source; store license metadata on every evidence row |
| P1 | **Confidence model** | Heuristic weighting vs learned/calibrated model | Start transparent heuristic; log data to train calibration later |
| P1 | **Sync vs async decision runs** | Blocking API vs job + webhook/SSE | Async job + SSE stream; no long-blocking requests |
| P1 | **Human-in-the-loop gate** | Auto-publish vs mandatory review for high-stakes | Configurable per module; default review for "high impact" decisions |
| P2 | **Real-time collaboration** | CRDT (Yjs) vs last-write-wins | LWW + presence first; CRDT later if demanded |
| P2 | **Billing engine** | Stripe Billing vs custom metering | Stripe + usage metering events |
| P2 | **Mobile** | Responsive web vs React Native | Responsive PWA first; RN only if retention demands |

---

*This blueprint is design-only. No production code is implemented yet.*
