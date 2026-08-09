# 15 — Folder Structure (V2 Lean)

## 15.1 Strategy
A **single-repo modular monolith**. Two deployable services (`api`, `worker`) share one Python application; the frontend is a sibling app. Boundaries between the "layers" are **Python packages inside one app**, not separate services — but structured so any package can be extracted later.

## 15.2 Layout
```
decisionos/
├── apps/
│   └── web/                     # Next.js frontend
├── app/                         # The Python monolith (imported by both runtimes)
│   ├── main.py                  # FastAPI app factory  (api runtime entry)
│   ├── worker.py                # Queue consumer       (worker runtime entry)
│   ├── api/                     # HTTP routers (auth, decisions, runs, report, billing, admin)
│   ├── services/                # service layer: router -> service -> store (added M0.2, ADR-0017)
│   ├── core/                    # config, security, RLS context, errors, logging
│   ├── domain/                  # PROPERTY domain config: intake, checklist, template, verdict space
│   ├── pipeline/                # the 4 roles: planner, research, reason_verify, report
│   ├── llm_gateway/             # model+tool access, routing, budgets, caching, sanitization, validation
│   ├── connectors/              # 5–8 source adapters + scheduler (uniform interface)
│   ├── trust/                   # band rubric + trust signals
│   ├── explain/                 # explainable-report assembly
│   ├── safety/                  # injection, sanitization, PII, output validation, egress guard
│   ├── eval/                    # golden datasets, regression, metrics, hallucination, review
│   ├── cost/                    # budgets, quotas, routing policy, cache, admission control
│   ├── store/                   # repositories over Postgres/Redis/S3; sets RLS tenant context
│   ├── models/                  # SQLAlchemy models
│   ├── schemas/                 # Pydantic request/response + internal typed state
│   └── migrations/              # Alembic
├── tests/                       # unit + integration + cross-cutting e2e
├── eval_data/                   # golden datasets (versioned)
├── infra/                       # Terraform / PaaS config (minimal)
├── docs/                        # V1 blueprint (reference)
├── docs-v2/                     # THIS lean blueprint
├── docker-compose.yml
├── Dockerfile                   # one image, two entrypoints (api / worker)
├── pyproject.toml
└── README.md
```

## 15.3 Why one `app/` with two entrypoints
- **`api`** runs `app.main:app`; **`worker`** runs `app.worker`. Same code, same models, same packages — no duplication, no cross-service serialization overhead, one place to reason about.
- The internal packages have the **same names and boundaries** as V1's would-be services, so extraction later is "move a package behind a network boundary," not "rewrite."

## 15.4 Package responsibilities
See [03-architecture §3.2](03-architecture.md) — each folder maps 1:1 to a package there. The critical ones for this product's differentiation: `trust`, `explain`, `safety`, `eval`, `cost`.

## 15.5 Boundary rules (enforced by lint/import-linter + CI)
- `domain` describes Property only; no other package hardcodes "property" logic — they read the domain config. → adding a domain = a sibling config, not edits everywhere.
- **All** model/tool calls go through `llm_gateway` (direct provider SDK imports elsewhere are lint-blocked).
- `connectors` are only invoked via the gateway/scheduler (for budgets + sanitization).
- `store` is the only package that talks to the database; it always sets the RLS tenant context.
- `apps/web` never imports Python packages.
- `pipeline` depends on `domain`, `llm_gateway`, `connectors`, `trust`, `explain`, `store` — never the reverse.

---
### Why / Alternatives / Trade-offs / Migration
- **Why one app, two entrypoints:** minimal ceremony, shared types, fastest iteration.
- **Alternatives:** separate service repos/packages per layer (V1) — deferred; premature.
- **Trade-offs:** api and worker deploy from the same image (can't version independently yet).
- **Migration:** promote a package to a service by putting a network interface in front of it; the boundary rules guarantee no hidden coupling ([17](17-migration-path.md)).
