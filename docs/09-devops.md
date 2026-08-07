# 9 — DevOps

## 9.1 Environments
`local` (Docker Compose) → `preview` (per-PR) → `staging` → `production`. Config via env vars + secrets manager; **no secrets in code or images**.

## 9.2 Containerization (Docker)
- Multi-stage builds; distroless/slim runtime images; non-root user; pinned base digests.
- Separate images: `api` (FastAPI), `worker` (Celery agents), `web` (Next.js), plus stock images for Postgres/Redis.
- Healthchecks + graceful shutdown (SIGTERM drains in-flight runs).

## 9.3 Local Dev — Docker Compose

```yaml
# docker-compose.yml (illustrative)
services:
  api:      { build: ./services/api, env_file: .env, ports: ["8000:8000"], depends_on: [db, redis] }
  worker:   { build: ./services/api, command: celery -A app.worker worker -l info, env_file: .env, depends_on: [db, redis] }
  beat:     { build: ./services/api, command: celery -A app.worker beat -l info, depends_on: [redis] }
  web:      { build: ./apps/web, ports: ["3000:3000"], env_file: .env.web }
  db:       { image: postgres:16, environment: [POSTGRES_PASSWORD], volumes: ["pgdata:/var/lib/postgresql/data"] }
  redis:    { image: redis:7 }
  minio:    { image: minio/minio, command: server /data, ports: ["9000:9000"] }
volumes: { pgdata: {} }
```

## 9.4 CI/CD — GitHub Actions

```mermaid
flowchart LR
    PR[Pull Request] --> LINT[Lint + Typecheck]
    LINT --> TEST[Unit + Integration Tests]
    TEST --> SEC[Security Scan + SBOM]
    SEC --> BUILD[Build + Push Images]
    BUILD --> PREVIEW[Deploy Preview Env]
    PREVIEW --> APPROVE{Merge to main}
    APPROVE --> STAGE[Deploy Staging + Smoke]
    STAGE --> PROD[Deploy Prod - canary]
```

- **Jobs:** ruff/mypy + eslint/tsc → pytest + vitest/playwright → Trivy/Grype + `pip-audit`/`npm audit` + SBOM → build & push (GHCR/ECR) → deploy.
- **Gates:** required checks, code owners, coverage threshold, no high-severity vulns.
- **Migrations:** run as a pre-deploy job (Alembic), forward-only, with a tested rollback path.
- **Deploys:** canary/blue-green on prod; automatic rollback on SLO breach.

## 9.5 Orchestration — Kubernetes (EKS)
- Deployments: `api`, `worker` (HPA on queue depth + CPU), `web`; CronJobs for backups/retention.
- Ingress: Nginx Ingress + cert-manager (TLS); WAF at edge (CloudFront/ALB + AWS WAF).
- Config/secrets: `ConfigMap` + External Secrets → AWS Secrets Manager/KMS.
- Autoscaling: HPA (pods) + Cluster Autoscaler (nodes); worker pool separate from API for isolation.
- Namespaces per environment; network policies restrict east-west traffic.

```mermaid
flowchart TB
    subgraph AWS
      CF[CloudFront + WAF] --> ALB[ALB / Ingress]
      ALB --> WEBP[web pods]
      ALB --> APIP[api pods]
      APIP --> RDS[(RDS Postgres Multi-AZ)]
      APIP --> EC[(ElastiCache Redis)]
      APIP --> SQS>Celery via Redis broker]
      WKR[worker pods HPA] --> RDS
      WKR --> S3[(S3 evidence/reports)]
      OBS[CloudWatch + OTel Collector]
    end
```

## 9.6 Async Infrastructure — Redis + Celery
- **Redis:** Celery broker + result backend, cache, rate-limit buckets, SSE pub/sub.
- **Celery:** worker pools per task class (research vs reasoning) so heavy LLM tasks don't starve fast ones; `acks_late` + idempotent tasks; per-task time limits; dead-letter handling.
- **Beat:** scheduled jobs (retention, usage rollups, evidence-freshness sweeps).
- **At scale:** evaluate **Temporal** for durable, resumable long agent workflows.

## 9.7 Managed AWS Services
RDS (Postgres, Multi-AZ, PITR) · ElastiCache (Redis) · S3 (versioned, lifecycle) · EKS · ECR · Secrets Manager + KMS · CloudFront + WAF · Route53 · SES (email) · CloudWatch.

## 9.8 Observability
- **Tracing:** OpenTelemetry across API → orchestrator → each agent → gateway → external calls. `run_id`/`trace_id` correlation. Per-run token & $ cost as span attributes.
- **Metrics:** RED (rate/errors/duration) per service; queue depth; run success rate; source availability; model latency/cost; confidence distribution.
- **Logging:** structured JSON, centralized (CloudWatch/Loki), PII-scrubbed.
- **Dashboards & alerts:** SLO burn-rate alerts, error budgets, on-call rotation (PagerDuty).

## 9.9 Backups & Disaster Recovery
| Aspect | Policy |
|--------|--------|
| DB backups | Automated daily + PITR (WAL); periodic restore drills |
| S3 | Versioning + cross-region replication; lifecycle to cheaper tiers |
| Secrets | Managed by Secrets Manager; rotation policy |
| **RPO** | ≤ 5 min (PITR) |
| **RTO** | ≤ 1 hour (documented runbook) |
| DR strategy | Warm standby in second region; IaC-reproducible; quarterly game-days |
| Backup integrity | Automated restore verification |

## 9.10 Infrastructure as Code
**Terraform** for all cloud resources (state in S3 + DynamoDB lock); Helm charts / Kustomize for K8s manifests; environment parity enforced via shared modules. Every infra change is a reviewed PR.

## 9.11 Cost Controls
Per-run cost caps enforced in the gateway; budget alerts; spot instances for stateless workers; model routing (cheap model for extraction, strong model for reasoning); caching of identical fetches/prompts.
