# `infra/`

Infrastructure-as-Code for the single-region managed deployment
([13-devops](../docs-v2/13-devops.md)): managed Postgres (+pgvector), managed Redis,
a container host, S3-compatible storage, and managed secrets. Kept minimal; every
infra change is a reviewed PR (ADR-0012 for local; no Kubernetes pre-Enterprise).

**Status (M0.1): intentionally empty.** No IaC is written yet because the managed
cloud vendor is **unresolved (open question OQ-4)** — see
[blueprint-freeze.md §6](../docs-v2/blueprint-freeze.md). Choosing a provider requires
explicit approval; until then, `local` (Docker Compose) is the only concrete
environment, and CI builds/tests but does **not** deploy.
