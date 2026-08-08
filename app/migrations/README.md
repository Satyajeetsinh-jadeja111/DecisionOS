# `app.migrations`

Alembic migration environment and versioned migrations (docs-v2/06 references the
schema; migrations are forward-only, run pre-deploy — [13 §13.5](../../docs-v2/13-devops.md)).

**Status:** empty in M0.1. Alembic is initialized in **M0.2** (sprint-0.md D1), and the
first schema migration lands in **M1.1**. `make migrate` becomes functional then.
