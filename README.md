<div align="center">

# DecisionOS

**The AI Operating System for Every Important Decision.**

*Research · Verify · Reason · Explain · Recommend — with evidence, not opinions.*

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Status: Pre-Implementation](https://img.shields.io/badge/status-pre--implementation-blue.svg)](docs-v2/blueprint-freeze.md)
[![Architecture: V2 Lean](https://img.shields.io/badge/architecture-V2%20Lean%20v2.0.0-informational.svg)](docs-v2/00-README.md)

</div>

---

## What is DecisionOS?

DecisionOS is an AI-powered **decision-intelligence platform**. Instead of returning links or a generic chatbot answer, it **researches trusted sources, verifies the evidence, reasons across it, explains *why*, highlights the risks, and recommends an action** — with a transparent confidence band and a full evidence trail.

The first product answers one high-stakes question extraordinarily well:

> ### “Should I buy this property?”

The long-term vision is a multi-domain platform, but **V1 focuses on validating one product**. The architecture is deliberately the *smallest* system that can grow into that platform after product-market fit.

## Project status

> **Implementation — the MVP runs end-to-end (through Milestone M1.2).**
> The architecture is **frozen** at **V2 Lean v2.0.0** ([blueprint-freeze.md](docs-v2/blueprint-freeze.md)). Work proceeds milestone by milestone ([sprint-0.md](docs-v2/sprint-0.md)); see the [development log](docs-v2/development-log.md).

| Milestone | Scope | Status |
|-----------|-------|--------|
| **M0.1** | Repo, `api`+`worker` skeleton, health, logging, Docker, CI | ✅ Done |
| **M0.2** | Auth, org/membership, RBAC, RLS, DB schema | ✅ Done |
| **M1.1** | Property domain config + decision data model | ✅ Done |
| **M1.2** | 4-role pipeline, LLM gateway (Gemini), connectors, run orchestration, SSE, sharing, outcomes, cost | ✅ Done |
| M2 | Semantic recall + Trust bands + explainability | ⬜ Next |

Through **M1.2**, a property decision runs the full journey — signup → decision → run → research/evidence → claims → verdict → report → outcome/share — with tenant RLS, provenance, and a provider-agnostic LLM gateway (Google Gemini behind it; a deterministic fake provider in tests). Try it: `make demo`.

## Core principles

1. **Product before platform** — ship a product, not a framework.
2. **One domain before many** — Property Intelligence only.
3. **Simple before scalable** — modular monolith, one database.
4. **Trust before features** — a confidently-wrong answer is the worst outcome.
5. **Evidence before opinions** — no claim without a source.
6. **Evaluation before optimization** — quality is measured, not assumed.
7. **Shipping before perfection** — earn the right to generalize.

## Architecture at a glance

| Aspect | Choice | Rationale |
|--------|--------|-----------|
| Backend | Python 3.12 + **FastAPI** | Async, typed, best AI ecosystem ([ADR-0002](docs-v2/adr/0002-fastapi.md)) |
| Frontend | **Next.js** + React + TypeScript | SSR/streaming, evidence-legible UI ([ADR-0003](docs-v2/adr/0003-nextjs.md)) |
| Data | **PostgreSQL + JSONB + pgvector** (one datastore) | Relational + document + vector, no graph yet ([ADR-0004](docs-v2/adr/0004-postgresql.md)) |
| Architecture | **Modular monolith**: `api` + `worker` | Low ops cost, boundaries preserved ([ADR-0001](docs-v2/adr/0001-modular-monolith.md)) |
| AI | **Four roles**: Plan · Research · Reason+Verify · Report | Fewer surfaces to eval & secure ([ADR-0007](docs-v2/adr/0007-four-ai-roles.md)) |
| Confidence | **Bands**: High / Medium / Low / Insufficient | Honest, no false precision ([ADR-0010](docs-v2/adr/0010-qualitative-confidence.md)) |
| First-class subsystems | Trust · Explainability · Evaluation · Safety · Cost Governance | They *are* the product |

## Repository layout

```
app/                Python monolith — api (app.main:app) + worker (app.worker)
apps/web/           Next.js frontend (blank shell in M0.1)
tests/              Backend test suite
eval_data/          Golden datasets (empty until M2)
infra/              IaC (empty until a cloud vendor is chosen — OQ-4)
docker-compose.yml  Local stack: api, worker, web, db (pgvector), redis, minio
Dockerfile          One image, two entrypoints
docs-v2/            ✅ Authoritative V2 Lean blueprint + governance + development-log.md
  └── adr/            Architecture Decision Records (15)
docs/               📚 Original V1 blueprint (superseded archive)
project.md          🧭 Living project handoff & change log
```

The full target structure and package boundaries are defined in
[docs-v2/15-folder-structure.md](docs-v2/15-folder-structure.md).

## Documentation

**Start here:** [`docs-v2/00-README.md`](docs-v2/00-README.md) — the blueprint index.

| To understand… | Read |
|----------------|------|
| Product direction | [Founder Decision Pack](docs-v2/founder-decision-pack.md) |
| The architecture | [Architecture](docs-v2/03-architecture.md) · [ADRs](docs-v2/adr/README.md) |
| The AI pipeline | [AI Pipeline](docs-v2/04-ai-pipeline.md) |
| How quality is enforced | [Decision Quality Specification](docs-v2/decision-quality-specification.md) |
| What’s locked & how to change it | [Blueprint Freeze](docs-v2/blueprint-freeze.md) |
| What to build first | [Sprint 0](docs-v2/sprint-0.md) |
| Whether we’re ready to build | [Engineering Readiness Review](docs-v2/engineering-readiness-review.md) |
| How lean grows into a platform | [Migration Path](docs-v2/17-migration-path.md) |

## Getting started

Local development uses Docker Compose ([ADR-0012](docs-v2/adr/0012-docker-compose.md)):

```bash
cp .env.example .env
docker compose up --build
```

- API: http://localhost:8000/v1/health/live · OpenAPI UI: http://localhost:8000/docs
- Web: http://localhost:3000

### Backend without Docker

Requires a local PostgreSQL + Redis reachable via the `DECISIONOS_*` env (see `.env.example`).

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"      # requires Python 3.12+
make test lint typecheck

make migrate                 # create schema, RLS, app role, seed connector sources
make api                     # terminal 1: API  → http://localhost:8000/docs
make worker                  # terminal 2: pipeline worker (consumes the run queue)
make demo                    # deterministic end-to-end demo (fake provider + stubs)
```

The **worker** executes analysis runs off the Redis queue; the **API** serves the app.
`make demo` (or `DECISIONOS_LLM_PROVIDER=fake python -m scripts.demo`) drives the whole
flow in-process and needs no external credentials. To use the real model instead, set
`DECISIONOS_LLM_PROVIDER=gemini` + `DECISIONOS_GEMINI_API_KEY=…` (server-side only).

Common tasks are wrapped in the [`Makefile`](Makefile) (`make up`, `make test`, `make lint`, `make fmt`, `make typecheck`, `make migrate`, `make api`, `make worker`, `make demo`).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md), the [Code of Conduct](CODE_OF_CONDUCT.md),
and the coding standards in [docs-v2/16-coding-standards.md](docs-v2/16-coding-standards.md).
All architectural changes require an ADR — see the
[change-management process](docs-v2/blueprint-freeze.md#8-change-management-process-after-freeze).

## Security

Please report vulnerabilities privately per [SECURITY.md](SECURITY.md). Do not open public issues for security problems.

## License

Released under the [MIT License](LICENSE).

---

<div align="center">
<sub>DecisionOS — decision support, not licensed legal or financial advice.</sub>
</div>
