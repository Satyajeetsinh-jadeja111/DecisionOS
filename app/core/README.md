# `app.core`

Cross-cutting foundations used by both runtimes:

- `config.py` — typed `pydantic-settings` (env-driven, fail-fast).
- `logging.py` — stdlib structured-JSON logging with `request_id`/`run_id` contextvars.
- `errors.py` — error hierarchy + RFC-9457 `problem+json` handlers.
- `middleware.py` — request-id correlation middleware.

**Boundary:** `core` has no dependency on higher layers; anything may depend on it.
