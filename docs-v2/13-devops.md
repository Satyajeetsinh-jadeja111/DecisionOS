# 13 — DevOps (V2 Lean)

> **Right-sized ops for a small team.** No Kubernetes, no multi-region, no service mesh. Two containers, one managed database, one managed cache, one object store. Buy managed services; spend engineering time on the product.

## 13.1 Environments
`local` (Docker Compose) → `preview` (per-PR, optional) → `production` (single region). Config via env vars + a secrets manager. No secrets in code/images.

## 13.2 Containers
Two images from one repo:
- **`api`** — FastAPI (Uvicorn/Gunicorn).
- **`worker`** — the pipeline runner (consumes the Redis queue).

Multi-stage, slim, non-root, healthchecks, graceful shutdown (drain in-flight runs on SIGTERM).

## 13.3 Local dev — Docker Compose
```yaml
services:
  api:    { build: ., command: uvicorn app.main:app --host 0.0.0.0 --port 8000, env_file: .env, depends_on: [db, redis], ports: ["8000:8000"] }
  worker: { build: ., command: python -m app.worker, env_file: .env, depends_on: [db, redis] }
  web:    { build: ./apps/web, env_file: .env.web, ports: ["3000:3000"] }
  db:     { image: pgvector/pgvector:pg16, environment: [POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB], volumes: ["pgdata:/var/lib/postgresql/data"] }
  redis:  { image: redis:7 }
  minio:  { image: minio/minio, command: server /data, ports: ["9000:9000"] }
volumes: { pgdata: {} }
```
*(Note: the DB image ships `pgvector`.)*

## 13.4 Deployment target (lean)
Any single-region managed setup, e.g.:
- **Managed Postgres** (with `pgvector`, automated backups + PITR).
- **Managed Redis.**
- **Container host** that runs the two images with autoscaling (a PaaS/container service — not self-managed K8s).
- **S3-compatible** object storage.
- **Managed secrets** + KMS.

```mermaid
flowchart TB
    CDN[CDN + TLS] --> WEB[web container]
    CDN --> API[api containers]
    API --> PG[(Managed Postgres + pgvector)]
    API --> REDIS[(Managed Redis)]
    WORKER[worker containers] --> PG
    WORKER --> REDIS
    WORKER --> S3[(Object storage)]
    API --> S3
    OBS[Logs + metrics + error tracking]
```

## 13.5 CI/CD (GitHub Actions)
```mermaid
flowchart LR
    PR --> Q[Lint + typecheck]
    Q --> T[Unit + integration tests]
    T --> E[Eval golden-set regression]
    E --> S[Dependency + secret + image scan]
    S --> B[Build images]
    B --> P[Deploy preview]
    P --> M{Merge to main}
    M --> PROD[Deploy prod + smoke test]
```
- **Eval regression is a required gate** ([07](07-evaluation-and-outcomes.md)) — a quality regression blocks release, same as a failing test.
- Migrations (Alembic) run as a pre-deploy step, forward-only, with a tested rollback.

## 13.6 Async execution (no workflow engine)
Redis queue + DB-backed run state-machine ([03](03-architecture.md §3.4)). A periodic **reaper** requeues runs stuck past a stage timeout (idempotent stages → safe at-least-once). Scheduled jobs: outcome follow-ups, usage rollups, cache/freshness sweeps, eval batches.

## 13.7 Observability
- **Structured JSON logs** with `run_id`/`org_id` correlation; PII-scrubbed.
- **Metrics:** request RED, queue depth, run success rate, per-run cost/tokens, connector health, eval metrics.
- **Error tracking** (e.g. Sentry-style).
- **Tracing** across `api → worker → gateway → connectors` (OpenTelemetry) — cheap to add now, invaluable for debugging runs.
- Alerts: error-rate, cost anomalies ([09](09-cost-governance.md)), connector health, quality drop.

## 13.8 Backups & DR (right-sized)
| Aspect | Policy |
|--------|--------|
| DB | Managed automated daily + PITR; periodic restore test |
| S3 | Versioning + lifecycle |
| Secrets | Managed store + rotation |
| RPO/RTO | RPO ≤ 1h, RTO ≤ few hours (acceptable pre-PMF; tightened for Enterprise) |

## 13.9 IaC
Terraform (or the PaaS's declarative config) for all cloud resources; every infra change is a reviewed PR. Keep it minimal.

---
### Why / Alternatives / Trade-offs / Migration
- **Why no K8s:** operational overhead a small team shouldn't pay pre-PMF.
- **Alternatives:** EKS + Terraform + multi-region (V1) — deferred to Enterprise.
- **Trade-offs:** less fine-grained scaling/portability now.
- **Migration:** containers are already the unit of deploy; moving to K8s later is repackaging manifests, not re-architecting ([17](17-migration-path.md)).
