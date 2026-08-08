# `app/` — the DecisionOS Python monolith

One package, two runtimes (ADR-0001, [15-folder-structure](../docs-v2/15-folder-structure.md)):

| Runtime | Entrypoint | Command |
|---------|-----------|---------|
| **api** | `app.main:app` | `uvicorn app.main:app` |
| **worker** | `app.worker` | `python -m app.worker` |

## Packages
| Package | Responsibility | Status (M0.1) |
|---------|----------------|---------------|
| `core` | config, logging, errors, middleware | ✅ implemented |
| `api` | HTTP routers (health only) | ✅ implemented |
| `store` | DB/Redis access + health checks | ✅ connectivity only |
| `eval` | evaluation gate (empty placeholder) | ✅ placeholder |
| `domain` | Property domain config | ⬜ M1.1 |
| `pipeline` | 4-role AI pipeline | ⬜ M1.2 |
| `llm_gateway` | model/tool choke point | ⬜ M1.2 |
| `connectors` | data-source adapters | ⬜ M1.2 |
| `trust` | confidence-band rubric | ⬜ M2.1 |
| `explain` | explainable report assembly | ⬜ M2.2 |
| `safety` | AI safety subsystem | ⬜ M3 |
| `cost` | cost governance | ⬜ M3 |
| `models` | SQLAlchemy models | ⬜ M1.1 |
| `schemas` | Pydantic I/O models | ⬜ grows from M1 |
| `migrations` | Alembic | ⬜ M0.2 / M1.1 |

Boundary rules between packages are declared in `pyproject.toml`
(`[tool.importlinter]`) and enforced in CI (§15.5).
