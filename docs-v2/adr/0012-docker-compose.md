# ADR-0012 — Docker Compose for Local Development

- **Status:** Accepted · **Date:** 2026-08-07

## Context
The stack has a few moving parts (api, worker, web, Postgres+pgvector, Redis, object storage). New engineers must get a working environment in minutes, and local should mirror production topology.

## Decision
Use **Docker Compose** as the local development environment: one `docker compose up` starts `api`, `worker`, `web`, `db` (pgvector image), `redis`, and `minio` (S3-compatible). Production uses the same images on a managed container host ([13](../13-devops.md), [ADR-0001](0001-modular-monolith.md)).

## Alternatives
- **Local native installs (venv + local Postgres/Redis):** no Docker overhead. Rejected — "works on my machine" drift; slow onboarding; env mismatch with prod.
- **Kubernetes / Tilt / Skaffold locally:** prod-like at scale. Rejected — heavy overhead for a small team pre-PMF; Compose is enough.
- **Dev containers only:** Rejected as sole option — Compose is more portable across editors/CI.

## Consequences
- ✅ Fast, reproducible onboarding; local mirrors prod topology; MinIO stands in for S3; pgvector image matches prod DB.
- ⚠️ Docker resource use on dev machines; Compose is not the prod orchestrator (that's the managed host).

## Future Migration
The same Dockerfiles/images deploy to a managed container host now and can be repackaged as Kubernetes manifests at the Enterprise/scale phase — no image changes ([13](../13-devops.md), [17](../17-migration-path.md)).
