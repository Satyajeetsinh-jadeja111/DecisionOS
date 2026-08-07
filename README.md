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

> ⚠️ **Design / pre-implementation phase — no application code yet.**
> The architecture is **frozen** at **V2 Lean v2.0.0** ([blueprint-freeze.md](docs-v2/blueprint-freeze.md)) and the project is ready to begin **Sprint 0** ([sprint-0.md](docs-v2/sprint-0.md)).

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
docs-v2/            ✅ Authoritative V2 Lean blueprint (18 docs) + governance
  ├── adr/            Architecture Decision Records (15)
  ├── founder-decision-pack.md
  ├── decision-quality-specification.md
  ├── blueprint-freeze.md
  ├── sprint-0.md
  └── engineering-readiness-review.md
docs/               📚 Original V1 blueprint (reference / migration only)
project.md          🧭 Living project handoff & change log
```

> The application source tree (`app/`, `apps/web/`, `infra/`) is defined in
> [docs-v2/15-folder-structure.md](docs-v2/15-folder-structure.md) and will be
> created in Sprint 0.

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

## Getting started (once implementation begins)

Local development will use Docker Compose ([ADR-0012](docs-v2/adr/0012-docker-compose.md)):

```bash
cp .env.example .env
docker compose up --build
```

> These commands are documented for the upcoming Sprint 0 setup; the compose
> file and services do not exist yet (design phase).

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
