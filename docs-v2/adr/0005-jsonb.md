# ADR-0005 — JSONB for Flexible / Domain Data

- **Status:** Accepted · **Date:** 2026-08-07

## Context
Several structures are semi-structured or domain-specific and will evolve fast: decision `inputs`, evidence `value`, run `trust_signals` / `coverage` / `checkpoint`, and report `content`. Forcing rigid columns on these early would mean constant migrations.

## Decision
Store evolving, domain-shaped payloads in **JSONB** columns, while keeping stable, queried, or constraint-bearing fields as first-class relational columns. Promote a JSONB field to a column once it stabilizes and needs indexing/constraints.

## Alternatives
- **Fully normalized columns everywhere:** strong constraints. Rejected — premature; churny migrations on fast-moving shapes.
- **Separate document database:** Rejected — a second datastore ([ADR-0004](0004-postgresql.md)).
- **Opaque TEXT/blob:** Rejected — not queryable/indexable; loses validation.

## Consequences
- ✅ Schema flexibility without migrations; GIN-indexable and queryable; validated at the app boundary by Pydantic.
- ⚠️ Weaker DB-level constraints on JSONB contents → validation discipline must live in code ([16](../16-coding-standards.md)).
- ⚠️ Risk of "everything in JSONB" sprawl → governance: only evolving/domain data; stabilized fields get promoted.

## Future Migration
Promotion path (JSONB → typed columns) is routine and incremental. When a second domain arrives, its domain-specific payloads live in JSONB shaped by that domain's config — additive, no core schema change ([17](../17-migration-path.md)).
