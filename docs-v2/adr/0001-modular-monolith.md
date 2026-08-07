# ADR-0001 — Modular Monolith (`api` + `worker`)

- **Status:** Accepted · **Date:** 2026-08-07 · **Deciders:** CTO/Principal Eng

## Context
DecisionOS has clear logical layers (HTTP, pipeline, connectors, trust, safety, eval, cost, store). The V1 blueprint leaned toward many services/layers. We are a small team optimizing for PMF, low ops cost, and fast iteration.

## Decision
Build a **modular monolith**: one codebase deployed as exactly **two runtimes** — `api` (FastAPI, request/response + SSE) and `worker` (report-run pipeline) — sharing all internal packages. Layers are **enforced package boundaries**, not network services.

## Alternatives
- **Microservices / per-layer services (V1 leaning):** independent scaling, team isolation. Rejected — premature ops cost (deploys, tracing across hops, distributed failure modes) for a small pre-PMF team.
- **Single unstructured app:** fastest to start. Rejected — no boundaries → guaranteed future rewrite.

## Consequences
- ✅ One mental model; local-to-prod parity; no inter-service serialization; fastest iteration.
- ✅ Import-linter-enforced boundaries preserve future extraction.
- ⚠️ `api` and `worker` deploy from one image (can't version independently yet).
- ⚠️ A heavy tenant can affect others → mitigated by admission control ([09](../09-cost-governance.md)).

## Future Migration
Each package is extraction-ready: put a network interface in front of a package to promote it to a service; the boundary rules guarantee no hidden coupling. Trigger: a package becomes a proven scaling/ownership bottleneck ([17](../17-migration-path.md)).
