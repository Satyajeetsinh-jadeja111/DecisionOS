# 3 — Software Architecture

## 3.1 Principles
- **Modular monolith → services.** Start as a well-bounded modular monolith (fast to build), extract services along agent/worker seams as load demands.
- **Domain modules are plugins.** The core knows nothing about "property"; modules register schema, agents, scoring, and report templates.
- **Everything is evidence-linked.** No claim without a source; no source without metadata.
- **Async by default.** Decision runs are jobs; the API never long-blocks.
- **Model-agnostic AI.** All LLM/tool access flows through a gateway.
- **Tenant isolation everywhere.** RLS + per-tenant scoping at every layer.

## 3.2 Layered View

```mermaid
flowchart TB
    subgraph Client
        WEB[Next.js Web App]
        API_CLIENT[Public API Clients / Partners]
    end

    subgraph Edge
        CDN[CDN / WAF]
        GW[API Gateway + Auth]
    end

    subgraph Backend[Backend Layer - FastAPI]
        REST[REST API Services]
        ORCH[Decision Orchestrator]
        BILL[Billing Service]
        NOTIF[Notification Service]
        ADMIN[Admin Service]
    end

    subgraph AI[AI Layer]
        PLANNER[Planner]
        AGENTS[Specialist Research Agents]
        REASON[Reasoning + FactCheck + Reviewer]
        WRITER[Report Writer]
        GWY[LLM/Tool Gateway]
    end

    subgraph Research[Research Layer]
        CONN[Data-Source Connectors]
        SCRAPE[Fetch/Scrape/Extract]
        NORM[Normalizer]
    end

    subgraph Knowledge[Knowledge Layer]
        KG[Knowledge Graph]
        VEC[Vector Index]
        EVID[Evidence Store]
    end

    subgraph Storage[Storage Layer]
        PG[(PostgreSQL)]
        REDIS[(Redis)]
        S3[(Object Store)]
    end

    subgraph Infra[Infrastructure Layer]
        Q[Celery Workers]
        OBS[Observability]
        SEC[Secrets/KMS]
    end

    WEB --> CDN --> GW --> REST
    API_CLIENT --> GW
    REST --> ORCH
    ORCH --> PLANNER --> AGENTS --> REASON --> WRITER
    AGENTS --> GWY
    REASON --> GWY
    WRITER --> GWY
    AGENTS --> CONN --> SCRAPE --> NORM --> EVID
    NORM --> KG
    NORM --> VEC
    REASON --> KG
    REST --> PG
    ORCH --> Q
    Q --> AGENTS
    REST --> REDIS
    EVID --> S3
    EVID --> PG
    KG --> PG
    VEC --> PG
    GWY --> SEC
```

## 3.3 Layer Responsibilities

### Frontend Layer
Next.js/React web app: guided intake, live run streaming (SSE), evidence explorer, maps, reports, collaboration, billing, admin. Talks only to the API Gateway. No direct DB or LLM access.

### Backend Layer (FastAPI)
| Service | Responsibility |
|---------|----------------|
| **REST API** | CRUD for orgs/users/projects/decisions/evidence/reports; auth; permissions |
| **Decision Orchestrator** | Owns run lifecycle: enqueue, checkpoint, stream progress, aggregate results, apply confidence & review gate |
| **Billing** | Plans, quotas, metering events, Stripe integration |
| **Notification** | Email/in-app; run-complete, mentions, dunning |
| **Admin** | Internal ops, feature flags, usage, audit access |

### AI Layer
The multi-agent system (full detail in [AI Architecture](04-ai-architecture.md)). Consumes tasks from the orchestrator, calls the **LLM/Tool Gateway**, writes evidence and claims to the Knowledge Layer.

**LLM/Tool Gateway** — single choke point for all model/tool calls: provider routing, retries/fallback, rate limiting, cost/token accounting, prompt-injection sanitation, caching, and audit. This is what makes the platform model-agnostic and observable.

### Research Layer
- **Connectors** — one adapter per external source (registries, maps, weather, satellite, finance, news, courts…). Uniform interface: `search`, `fetch`, `capabilities`, `license`, `rate_limits`.
- **Fetch/Scrape/Extract** — retrieval + structured extraction (LLM-assisted where needed) into candidate facts.
- **Normalizer** — de-dupes, canonicalizes units/entities, attaches metadata, emits Evidence + graph nodes/edges.

### Reasoning Layer
Reasoning, fact-checking, and review agents that turn verified evidence into claims and a defensible recommendation with confidence. Enforces "no unbacked claim" and surfaces conflicts.

### Knowledge Layer
- **Evidence Store** — canonical evidence records (Postgres rows + artifacts in S3).
- **Knowledge Graph** — entities & relationships across decisions ([KG doc](05-knowledge-graph.md)).
- **Vector Index** — `pgvector` for semantic retrieval / memory reuse.

### Storage Layer
PostgreSQL (system of record), Redis (cache, queues, rate limits, SSE pub/sub), S3 (artifacts, reports, raw fetched docs).

### Infrastructure Layer
Celery workers (agent execution), observability (traces/metrics/logs), KMS/secrets, IaC. See [DevOps](09-devops.md).

## 3.4 Decision Run — Runtime Sequence

```mermaid
sequenceDiagram
    participant U as User
    participant API as REST API
    participant ORCH as Orchestrator
    participant Q as Celery
    participant PL as Planner
    participant RA as Research Agents
    participant KL as Knowledge Layer
    participant RE as Reasoning/Review
    participant RW as Report Writer

    U->>API: POST /decisions/{id}/runs
    API->>ORCH: create run (async)
    API-->>U: 202 Accepted (run_id) + SSE URL
    ORCH->>Q: enqueue plan task
    Q->>PL: build research plan
    PL-->>ORCH: plan (tasks graph)
    ORCH->>Q: fan-out research tasks (parallel)
    Q->>RA: execute (per source)
    RA->>KL: write Evidence + graph
    RA-->>ORCH: progress events -> SSE -> U
    ORCH->>RE: verify + reason + review
    RE->>KL: read evidence / write claims
    RE-->>ORCH: claims + confidence
    ORCH->>RW: generate report
    RW-->>ORCH: report artifact
    ORCH-->>U: run complete (SSE) + notification
```

## 3.5 Module Plugin Contract
A Decision Module registers:
```
module = {
  key: "property",
  intake_schema: JSONSchema,          # UI + validation
  entities: [...],                    # graph entity types it uses
  agents: [...],                      # which specialist agents + configs
  scoring: ScoringSpec,               # how evidence -> confidence -> verdict
  report_template: TemplateRef,       # report structure
  outcomes: ["Buy","Caution","Avoid"] # verdict space
}
```
Core services discover modules via a registry; adding a domain = adding a module package, **no core changes**.

## 3.6 Scaling Path
1. **v1:** modular monolith + Celery workers + single Postgres + Redis.
2. **Growth:** extract AI Layer workers into their own autoscaling pool; read replicas; move graph to Neo4j if traversal-bound.
3. **Scale:** service-per-bounded-context (orchestrator, connectors, billing); consider Temporal for durable long-running agent workflows; regional sharding for tenancy.

## 3.7 Cross-Cutting Concerns
Auth & RBAC, multi-tenancy (RLS), idempotency keys on run creation, rate limiting (per user/org/API key), structured logging with `run_id`/`trace_id`, cost accounting per run, feature flags, and graceful degradation on any external dependency.
