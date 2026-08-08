"""Persistence access layer — the only package permitted to talk to Postgres/Redis/S3.

M0.1 scope: connectivity + health checks only. Repositories, SQLAlchemy models,
Alembic migrations, and the RLS tenant-context setter arrive in M0.2 with the
schema (docs-v2/05-data-model.md, ADR-0015). Keeping DB access funnelled here is
what makes the future RLS guarantee enforceable in one place (§15.5).
"""
