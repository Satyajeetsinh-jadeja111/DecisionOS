# `app.api`

Thin HTTP routers for the `api` runtime ([11-api-spec](../../docs-v2/11-api-spec.md)).
Routers validate/serialize and delegate to services — no business logic here
([16 §16.2](../../docs-v2/16-coding-standards.md)).

**M0.1:** `health.py` only — `/v1/health/live` and `/v1/health/ready`. Auth,
decisions, runs, report, billing, and admin routers arrive in later milestones.
