# `app.models`

SQLAlchemy ORM models for the schema in [05-data-model](../../docs-v2/05-data-model.md).

**Boundary:** models are used only via `store` repositories; ORM objects are never
exposed directly at the HTTP boundary — Pydantic `schemas` mediate ([16 §16.2](../../docs-v2/16-coding-standards.md)).

**Status:** empty in M0.1 (no tables yet). Introduced in **M1.1** with the migrations.
