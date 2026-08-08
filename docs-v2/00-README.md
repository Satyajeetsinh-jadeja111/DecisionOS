# DecisionOS — V2 Lean Blueprint

> **The AI Operating System for Every Important Decision** — starting with *one* decision, done extraordinarily well.
>
> **V1 answered "what's the ideal platform?" V2 answers "what's the smallest thing that can *become* that platform after we've proven people trust it?"**

This is a ground-up rewrite optimized for **product-market fit with a small team**, not theoretical scale. V1 remains in [`../docs/`](../docs/) for reference and to show the migration path we are deliberately deferring — not deleting.

---

## The one-sentence thesis

Build the **best possible answer to "Should I buy this property?"** — evidence-backed, explainable, safe, and continuously evaluated — on the **smallest architecture** (a modular monolith, one database, a four-step AI pipeline) that we can grow into a multi-domain platform *after* PMF.

## Core principles (the whole design in seven lines)

1. **Product before platform** — ship a product, not a framework.
2. **One domain before many** — Property Intelligence only.
3. **Simple systems before distributed systems** — modular monolith, 2 services.
4. **Trust before features** — a wrong-but-confident answer is the worst outcome.
5. **Evidence before opinions** — no claim without a source.
6. **Evaluation before optimization** — measure quality before tuning.
7. **Shipping before perfection** — earn the right to generalize.

---

## What changed from V1 → V2 (and why)

| Area | V1 | V2 (Lean) | Why |
|------|----|-----------|-----|
| AI | 14 orchestrated agents | **4 logical roles** (Plan · Research · Reason+Verify · Report) | Fewer prompt surfaces to eval/secure/debug; one person can reason about it |
| Research | Autonomous specialist agents | **Tools/connectors** called by one loop | Specialists are really tools+prompts, not services |
| Data | Postgres + AGE + Neo4j + pgvector | **Postgres + JSONB + pgvector only** | No graph earns its keep pre-volume; removes a datastore + split-store retrieval problem |
| Versioning | Bitemporal | **Immutable evidence + `observed_at`** | Reproducibility without the schema/query cost |
| Architecture | Layered near-services | **Modular monolith: `api` + `worker`** | Drastically lower ops cost; boundaries preserved as packages |
| Domains | Module SDK + registry + marketplace | **Hardcoded Property + light domain config** | Right abstraction comes after the 3rd domain, not before the 1st |
| Confidence | Numeric 0–100 | **Bands: High / Medium / Low / Insufficient** | Honest; no false precision without calibration data |
| Sources | "Hundreds" | **5–8 high-quality** | Depth + legal safety beats breadth |
| Trust/Explainability | Implicit | **First-class layers** | They *are* the product |
| Evaluation | A testing sub-bullet | **First-class subsystem + its own sprint** | A trust product with no evals is flying blind |
| Outcome feedback | Absent | **First-class loop** | The only way to ever calibrate |
| Safety | A security section | **First-class AI Safety subsystem** | The product ingests attacker-influenceable content |
| Cost | Budgets mentioned | **Cost Governance subsystem** | LLM+API spend is a survival concern |

## What we are explicitly NOT building in V2 (deferred, not deleted)

Graph database · specialized runtime agents · module SDK · marketplace · advanced simulations · numeric calibrated confidence · multi-region/data-residency · plugin architecture. Each has a defined re-entry point in [17-migration-path](17-migration-path.md).

---

## Document index

| # | Document | Purpose |
|---|----------|---------|
| 0 | [README](00-README.md) | This file — thesis, principles, index, open decisions |
| 1 | [Vision & Product](01-vision-and-product.md) | Lean positioning, scope, personas, business model, GTM, pricing |
| 2 | [PRD](02-prd.md) | Property MVP features, workflows, stories, ACs, permissions, edge/failure, NFRs |
| 3 | [Architecture](03-architecture.md) | Modular monolith, `api`+`worker`, packages, diagrams |
| 4 | [AI Pipeline](04-ai-pipeline.md) | The 4 roles, tools, prompts, failure recovery, parallelism |
| 5 | [Data Model](05-data-model.md) | Postgres + JSONB + pgvector, ER, RLS, audit, **graph-ready** schema |
| 6 | [Trust & Explainability](06-trust-and-explainability.md) | Trust Layer, confidence bands (exact rules), Explainability Layer |
| 7 | [Evaluation & Outcomes](07-evaluation-and-outcomes.md) | Golden sets, regression, hallucination tracking, human review, outcome loop |
| 8 | [Safety & Security](08-safety-and-security.md) | AI Safety subsystem + platform security (auth, RBAC, RLS, encryption) |
| 9 | [Cost Governance](09-cost-governance.md) | Budgets, quotas, LLM routing, caching, admission control |
| 10 | [Connectors](10-connectors.md) | 5–8 sources; retries, caching, scheduling, licensing, health |
| 11 | [API Spec](11-api-spec.md) | REST surface + OpenAPI excerpt |
| 12 | [Frontend](12-frontend.md) | Screens, design system, dark mode, accessibility |
| 13 | [DevOps](13-devops.md) | Docker, CI, minimal cloud, observability, backups |
| 14 | [Roadmap](14-roadmap.md) | MVP→Beta→Enterprise→Platform, milestones, sprints, risks, assumptions |
| 15 | [Folder Structure](15-folder-structure.md) | Lean monorepo |
| 16 | [Coding Standards](16-coding-standards.md) | Python, FastAPI, React, TS, testing, git |
| 17 | [Migration Path](17-migration-path.md) | How each deferred capability comes back after PMF |

Every document follows the same discipline: **Decision → Why → Alternatives considered → Trade-offs → Future migration path.**

---

## Technology defaults (V2)

| Area | Choice | One-line why |
|------|--------|--------------|
| Backend | Python 3.12 + FastAPI | Async, typed, best AI ecosystem |
| Frontend | Next.js + React + TypeScript + Tailwind | SSR/streaming, fast DX |
| Datastore | **PostgreSQL 16 + JSONB + pgvector** | One engine for relational, documents, and vectors |
| Cache/Queue | Redis 7 + a simple durable job runner | Queue, cache, rate limits, run state |
| Object store | S3 (MinIO in dev) | Snapshots, reports |
| LLM | **Google Gemini API through the DecisionOS LLM Gateway** (hosted, not local AI; ADR-0016). Gateway stays provider-agnostic; Gemini Pro reasons, Gemini Flash extracts | Provider chosen; boundary keeps it swappable |
| Runtimes | **`api` + `worker`** only | Modular monolith |
| Deploy | Docker → one small cloud (managed Postgres/Redis, container host) | Low ops cost |

## Open architectural decisions (V2)

> Deliberately short — most V1 open decisions were *resolved by choosing lean*.

| Pri | Decision | Recommended default |
|-----|----------|---------------------|
| P0 | Durable job runner choice (Redis+RQ vs Celery vs lightweight custom state-machine) | Start with a **simple DB-backed job + Redis queue** state-machine; revisit Temporal only post-PMF |
| P0 | Which 5–8 Property data sources (by coverage + license) | Legal/coverage review; see [10-connectors](10-connectors.md) |
| ~~P0~~ ✅ Resolved | LLM provider behind the gateway | **Google Gemini API** (hosted; not local AI) — see [ADR-0016](adr/0016-gemini-mvp-provider.md). Gateway stays provider-agnostic; adapter built in M1.2 |
| P1 | Report export format priority (PDF vs shareable web) | Shareable web page first, PDF second |
| P1 | Human-review trigger policy for MVP | Manual spot-audit in MVP; automated gate at Beta |
| P2 | Managed cloud vendor | Any single-region managed Postgres+Redis+container host |

*Design-only. No application code in this blueprint.*
