# `app.models`

SQLAlchemy ORM models for the schema in [05-data-model](../../docs-v2/05-data-model.md).

**Boundary:** models are used only via `store` repositories; ORM objects are never
exposed directly at the HTTP boundary — Pydantic `schemas` mediate ([16 §16.2](../../docs-v2/16-coding-standards.md)).

**Status:** ✅ M0.2 added the auth/tenancy models; **M1.1** added the decision-side
models (decision, report_run, source, evidence, claim, claim_evidence, report,
report_share, run_event, outcome). `evidence.embedding` (vector) is deferred to M2
(ADR-0018, D-3).
