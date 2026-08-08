# `app.schemas`

Pydantic request/response models (the HTTP contract, [11-api-spec](../../docs-v2/11-api-spec.md))
and internal typed state passed between pipeline roles.

**Boundary:** schemas mediate every I/O boundary; ORM `models` are never serialized
directly ([16 §16.2](../../docs-v2/16-coding-standards.md)).

**Status:** structural placeholder (M0.1). Grows with each endpoint from M1.
