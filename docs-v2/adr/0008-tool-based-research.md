# ADR-0008 — Tool/Connector-Based Research (Not Autonomous Agents)

- **Status:** Accepted · **Date:** 2026-08-07

## Context
Research means fetching facts from external sources (registry, zoning, hazard, valuation, maps, news, court). "Autonomous research agents" that decide their own goals are hard to bound for cost, safety, and reproducibility.

## Decision
Model each data source as a **connector = a typed tool** with a uniform interface (`search/fetch/capabilities/license/rate_limits/health`). The Research role calls these tools according to the Planner's checklist, using **retrieve-then-extract** (deterministic fetch → cheap-model extraction that must quote the source span). Tool calls run in parallel with per-tool timeouts.

## Alternatives
- **Autonomous research agents (per source):** flexible exploration. Rejected — unbounded cost, weaker reproducibility, larger injection surface, harder to eval.
- **One giant web-scrape + let the model figure it out:** Rejected — unreliable, legally risky, easy to poison.

## Consequences
- ✅ Bounded, testable, cacheable, rate-limitable, license-aware research; deterministic where possible; grounded extraction reduces fabrication.
- ✅ A source is swappable behind its interface; failures degrade gracefully (`source_unavailable` marker → Trust penalty).
- ⚠️ Less "creative" discovery than a free agent — acceptable; the checklist defines what must be covered.

## Future Migration
The uniform interface + connector scheduler is the substrate for scaling to many sources and new domains. An autonomous exploration agent could later be added as *one more tool-user* behind the gateway, without changing the connector contract ([10](../10-connectors.md), [17](../17-migration-path.md)).
