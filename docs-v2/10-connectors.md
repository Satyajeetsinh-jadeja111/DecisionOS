# 10 — Connector System (V2 Lean)

> **5–8 high-quality sources, not "hundreds."** Depth and legal safety on the sources that matter beats breadth. Connectors are **tools** the Research role calls — not autonomous agents.

## 10.1 The V2 source set (Property)
Chosen to cover the **critical checklist items** ([06](06-trust-and-explainability.md)) with the highest-tier sources available and clear licensing. Exact vendors are a P0 legal/coverage decision ([00](00-README.md)); the *categories* are fixed:

| # | Connector | Covers critical item | Typical tier |
|---|-----------|----------------------|--------------|
| 1 | **Property registry / title** | Ownership, encumbrances/liens | T1 |
| 2 | **Zoning / land-use / permits** | Legal use, restrictions | T1 |
| 3 | **Hazard / flood / environmental** | Hazard exposure | T1/T2 |
| 4 | **Valuation / comparables** | Fair value | T2 |
| 5 | **Geospatial / maps / POIs** | Location context, accessibility | T2 |
| 6 | **News / local events** | Reputation, recent events | T3 |
| 7 | **Court / legal records** *(where lawful)* | Disputes, judgments | T1 |
| 8 | **Listing / market context** *(as context only)* | Asking price, market signal | T4 (corroborate) |

We ship the **smallest set that can cover every critical item at least at WEAK**, and prioritize T1/T2 for STRONG coverage.

## 10.2 Uniform connector interface
Every connector implements the same contract so the Research role treats them uniformly and the gateway can govern them:

| Capability | Purpose |
|------------|---------|
| `search(query)` / `fetch(target)` | Retrieve raw data |
| `capabilities()` | What critical items it can serve |
| `license()` | Redistribution terms → gates what appears in reports/exports ([08](08-safety-and-security.md)) |
| `rate_limits()` | Feeds the connector scheduler ([09](09-cost-governance.md)) |
| `health()` | Liveness for monitoring |

## 10.3 Cross-cutting connector behaviors (required)
| Behavior | Design |
|----------|--------|
| **Retries** | Exponential backoff + jitter; capped attempts; on final failure emit `source_unavailable` evidence (never silent) |
| **Caching** | Fetch cache keyed by source+target, TTL per source freshness policy; respects license ([09](09-cost-governance.md §9.4)) |
| **Scheduling** | Central scheduler with per-source token buckets and **fair-share across tenants** — external rate limits are a shared, global resource |
| **Rate limiting** | Enforced by the scheduler before any call; backpressure when a source is saturated |
| **Licensing awareness** | Every fetched fact carries its license; export/share layer honors it |
| **Health monitoring** | Per-connector success rate, latency, error types; alert + auto-degrade unhealthy sources |
| **Sanitization** | All fetched content passes `safety` sanitization before extraction ([08](08-safety-and-security.md)) |

## 10.4 Research call flow
```mermaid
flowchart TD
    PLAN[Plan item: e.g. verify ownership] --> SCHED{Connector scheduler:\nrate limit + budget ok?}
    SCHED -- no --> WAIT[Backpressure / queue]
    SCHED -- yes --> CACHE{Fetch cache hit?}
    CACHE -- yes --> USE[Use cached raw data]
    CACHE -- no --> FETCH[Connector fetch + retries]
    FETCH --> STORE[Store snapshot in S3 + cache]
    USE --> SAN[Sanitize]
    STORE --> SAN
    SAN --> EXT[Extract structured evidence + quoted span]
    EXT --> EVID[Evidence: tier, freshness, license]
    FETCH -- hard fail --> UNAVAIL[source_unavailable marker]
```

## 10.5 Health & degradation
- A connector failing health checks is **auto-degraded** (skipped with a marker) so one bad source never fails a whole run — its absence lowers Completeness in the Trust Layer instead.
- Health status is visible in the admin console ([12](12-frontend.md)).

---
### Why / Alternatives / Trade-offs / Migration
- **Why 5–8:** each connector is real, ongoing effort (auth, formats, ToS, upkeep); a few excellent ones build more trust than many shallow ones.
- **Alternatives:** generic web scraping at scale — rejected: unreliable, legally risky, easy to poison.
- **Trade-offs:** narrower coverage; some questions unanswerable → honestly reported as Unknowns.
- **Migration:** the uniform interface + scheduler is exactly the substrate for scaling to many sources and new domains post-PMF — adding a source is implementing one interface, adding a domain is a new connector set ([17](17-migration-path.md)).
