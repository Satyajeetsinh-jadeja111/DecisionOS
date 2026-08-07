# ADR-0015 — Row-Level Security for Tenant Isolation

- **Status:** Accepted · **Date:** 2026-08-07

## Context
DecisionOS is multi-tenant from day one. Tenant isolation is the platform's core trust guarantee; a cross-tenant leak is catastrophic. Enforcing isolation only in application query code is fragile — one missing `WHERE org_id = ?` leaks data. The V1 design also left a gap: background **workers** write tenant data but the isolation mechanism was described only for the API.

## Decision
Enforce tenant isolation with PostgreSQL **Row-Level Security** on every tenant-owned table. The application connects as a **non-privileged role** (never the table owner, so RLS can't be bypassed) and sets `app.current_org` before any query. This is enforced in **both `api` (per request) and `worker` (per task, from the run's `org_id`)**, all through the single `store` package. An automated test proves a worker cannot read/write across tenants.

## Alternatives
- **Application-level scoping only (`WHERE org_id`):** simple. Rejected — one forgotten clause = a breach; not defense-in-depth.
- **Schema-per-tenant:** strong isolation. Rejected for MVP — operational overhead (migrations × N schemas) unjustified pre-scale; kept as an Enterprise option.
- **Database-per-tenant:** strongest. Rejected — far too much ops cost now.

## Consequences
- ✅ Defense-in-depth: even a buggy query cannot cross tenants; isolation enforced at the engine.
- ✅ Closes the V1 worker-bypass gap explicitly (non-privileged role + per-task context + test).
- ⚠️ Every DB session must set the org context (centralized in `store`); RLS adds minor query overhead; some admin/cross-tenant ops need a deliberate, audited elevated path.

## Future Migration
For enterprise tenants needing stronger isolation, move to **schema-per-tenant** (or dedicated DB) behind the same `store` interface — application code is unaffected ([05 §5.6](../05-data-model.md), [08](../08-safety-and-security.md), [17](../17-migration-path.md)).
