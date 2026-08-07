# 3 — Architecture (V2 Lean)

## 3.1 Shape: a modular monolith with two runtimes
Exactly **two deployable services**, sharing one codebase:

- **`api`** — FastAPI: HTTP, auth, RBAC/RLS, decision CRUD, run creation, SSE progress, billing, report serving.
- **`worker`** — executes Report Runs (the AI pipeline) off a queue.

Everything else is an **internal package** with enforced boundaries. This is not a step down from "microservices" — it's the right size for a small team, and the package seams preserve the option to extract services later without a rewrite.

```mermaid
flowchart TB
    subgraph Client
      WEB[Next.js Web App]
    end
    subgraph api[api service - FastAPI]
      HTTP[REST + SSE]
      AUTHZ[Auth / RBAC / RLS context]
      RUNS[Run intake + admission control]
    end
    subgraph worker[worker service]
      PIPE[Pipeline runner: Plan->Research->Reason+Verify->Report]
    end
    subgraph packages[Internal packages - shared]
      DOMAIN[domain - Property config, entities, checklist]
      PIPELINE[pipeline - the 4 roles]
      GATEWAY[llm_gateway - model+tool access, budgets, sanitization]
      CONNECTORS[connectors - 5-8 sources]
      TRUST[trust - bands + signals]
      EXPLAIN[explain - report assembly]
      SAFETY[safety - injection/PII/validation]
      EVAL[eval - golden sets, metrics]
      COST[cost - budgets, quotas, routing, cache]
      STORE[store - repositories over Postgres/Redis/S3]
    end
    subgraph data[Data]
      PG[(PostgreSQL + JSONB + pgvector)]
      REDIS[(Redis - queue, cache, SSE, rate limits)]
      S3[(S3 - snapshots, reports)]
    end

    WEB --> HTTP
    HTTP --> AUTHZ --> RUNS
    RUNS -->|enqueue| REDIS
    REDIS -->|dequeue| PIPE
    PIPE --> PIPELINE
    PIPELINE --> GATEWAY
    PIPELINE --> CONNECTORS
    PIPELINE --> TRUST
    PIPELINE --> EXPLAIN
    GATEWAY --> SAFETY
    GATEWAY --> COST
    CONNECTORS --> COST
    PIPE --> STORE
    HTTP --> STORE
    STORE --> PG
    STORE --> S3
    PIPE -->|progress events| REDIS
    HTTP -->|SSE from| REDIS
    EVAL -. offline .-> PIPELINE
```

## 3.2 Package responsibilities
| Package | Responsibility | Notes |
|---------|----------------|-------|
| `domain` | Property **domain config**: intake schema, research checklist, entity shapes, report template, verdict space | The one place "Property" lives → adding a domain later = a new config package |
| `pipeline` | The 4 roles (Plan, Research, Reason+Verify, Report) as plain functions/classes | No per-role services |
| `llm_gateway` | Single choke point for **all** model + tool calls: routing, retries/fallback, caching, budget enforcement, prompt-injection sanitization, output validation, cost/token logging | The most important package for safety + cost |
| `connectors` | 5–8 source adapters with a uniform interface (`search/fetch/capabilities/license/health`) | Called *as tools* |
| `trust` | Computes confidence bands + trust signals from evidence | Deterministic, testable rules |
| `explain` | Assembles the explainable report (Why/Why-not/…) from claims + trust | |
| `safety` | Injection defense, content sanitization, PII detection/redaction, tool-permission boundaries, output validation | Used by gateway + connectors |
| `eval` | Golden datasets, metrics, regression harness, hallucination checks | Runs offline + in CI |
| `cost` | Per-run/tenant budgets, connector quotas, LLM routing policy, cache, admission control | |
| `store` | Repositories over Postgres/Redis/S3; sets RLS tenant context (incl. in worker) | Enforces tenant isolation everywhere |

## 3.3 Run lifecycle (sequence)

```mermaid
sequenceDiagram
    participant U as User
    participant API as api
    participant Q as Redis queue
    participant W as worker
    participant G as llm_gateway
    participant C as connectors
    participant DB as Postgres

    U->>API: POST /decisions/{id}/runs
    API->>API: authz + admission control (cost/quota)
    API->>DB: create run (status=queued)
    API->>Q: enqueue run_id
    API-->>U: 202 + stream_url
    Q->>W: dequeue run_id
    W->>DB: set tenant context (RLS); status=planning
    W->>G: PLAN (build checklist)
    W->>C: RESEARCH (parallel tool calls) -> evidence
    W->>DB: persist evidence (immutable)
    W->>G: REASON+VERIFY -> claims, conflicts
    W->>W: TRUST -> band + signals
    W->>G: REPORT -> explainable report
    W->>DB: persist claims, report; status=complete
    W-->>Q: progress events (each stage)
    API-->>U: SSE progress + complete
```

## 3.4 Durable runs without a workflow engine
V2 does **not** adopt Temporal/Celery-heavy orchestration. Instead:
- A **DB-backed run state-machine** (`run.status` + `run.stage` + `run.checkpoint` JSONB) is the source of truth.
- A **Redis queue** delivers work; the worker updates state after each stage (idempotent steps).
- On crash, a run stuck in a non-terminal stage past a timeout is **requeued from its last checkpoint** by a periodic reaper.

This gives resumability and at-least-once execution with idempotent stages — enough for tens of concurrent runs — without operating a workflow platform.

## 3.5 Domain configuration (not an SDK)
"Property" is a **code-level config object** in `domain`, e.g. it declares: intake fields, the research checklist (what must be covered), which connectors to use, the report template, and the verdict space. Adding a second domain later means adding a sibling config + its connectors — an additive change, not a framework. We extract a real SDK only after the **third** domain reveals the true seams (rule of three).

## 3.6 Cross-cutting concerns
Auth/RBAC, multi-tenancy via **RLS enforced in both `api` and `worker`**, structured logging with `run_id`, per-run cost accounting, feature flags, and graceful degradation on every external dependency.

---
### Why / Alternatives / Trade-offs / Migration
- **Why modular monolith:** lowest ops cost, one mental model, fastest iteration; boundaries keep future extraction cheap.
- **Alternatives:** (a) microservices/layered services (V1) — rejected: premature ops cost; (b) single unstructured app — rejected: no boundaries → future rewrite.
- **Trade-offs:** no independent per-layer scaling yet; a heavy tenant can affect others (mitigated by admission control in [09](09-cost-governance.md)).
- **Migration:** each package is service-extraction-ready; the DB-backed state-machine can be swapped for Temporal, and `worker` split by stage, when volume justifies it ([17](17-migration-path.md)).
