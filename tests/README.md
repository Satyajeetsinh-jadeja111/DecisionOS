# `tests/`

Backend test suite ([16 §16.4](../docs-v2/16-coding-standards.md)). Run with `make test`
(or `pytest`).

**M0.1 coverage:** settings (load/override/fail-fast), health endpoints (`live`,
`ready`, root), request-id header, and structured-logging correlation. Integration
tests against an ephemeral Postgres (testcontainers) and the tenant-isolation test
arrive in **M0.2** with the schema and RLS.

**Rules:** deterministic only — no arbitrary sleeps; poll for conditions. Never test
mock behavior; never add test-only methods to production classes.
