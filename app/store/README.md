# `app.store`

The **only** package that talks to Postgres/Redis/S3 (§15.5). Funnelling data access
here is what makes the future RLS tenant-context guarantee enforceable in one place
(ADR-0015).

**M0.1:** connectivity + health probes only —
- `engine.py` — async SQLAlchemy engine + `check_database()` (`SELECT 1`).
- `redis.py` — async Redis client + `check_redis()` (`PING`).

Repositories, the RLS `app.current_org` setter, and S3 access arrive in **M0.2/M1**.
