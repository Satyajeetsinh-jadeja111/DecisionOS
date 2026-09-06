<div align="center">

# DecisionOS

**The AI Operating System for Every Important Decision.**

*Research · Verify · Reason · Explain · Recommend — with evidence, not opinions.*

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Backend: Python 3.12 · FastAPI](https://img.shields.io/badge/backend-Python%203.12%20·%20FastAPI-3776AB.svg)](pyproject.toml)
[![Frontend: Next.js 14 · TypeScript](https://img.shields.io/badge/frontend-Next.js%2014%20·%20TypeScript-000000.svg)](apps/web/package.json)
[![Architecture: V2 Lean](https://img.shields.io/badge/architecture-V2%20Lean%20v2.0.0-informational.svg)](docs-v2/00-README.md)
[![CI](https://img.shields.io/badge/CI-lint%20·%20types%20·%20tests%20·%20eval--gate-brightgreen.svg)](.github/workflows/ci.yml)

</div>

---

## What is DecisionOS?

DecisionOS is an AI-powered **decision-intelligence platform**. Instead of returning links or a generic chatbot answer, it **researches trusted sources, verifies the evidence, reasons across it, explains _why_, highlights the risks, and recommends an action** — with a transparent confidence band and a full evidence trail.

The first product answers one high-stakes question extraordinarily well:

> ### “Should I buy this property?”

You describe a decision, DecisionOS runs a multi-role AI pipeline, and you get back a **verdict** (e.g. _“Buy with caution”_), a **confidence band**, an **evidence dossier** with source tiers and provenance, **claims** that were verified against that evidence, and a plain-language **explanation** where every finding cites the evidence it rests on. You can share a read-only report link and record the real-world **outcome** to close the quality loop.

The long-term vision is a multi-domain platform; **V1 deliberately validates one product** with the smallest system that can grow into that platform after product-market fit.

---

## Table of contents

- [Feature highlights](#feature-highlights)
- [How it works](#how-it-works)
- [Why DecisionOS is different](#why-decisionos-is-different)
- [Tech stack](#tech-stack)
- [Project status](#project-status)
- [Quick start (local)](#quick-start-local)
- [Alternative: run the app on your host](#alternative-run-the-app-on-your-host)
- [Configuration reference](#configuration-reference)
- [Running the tests & quality gates](#running-the-tests--quality-gates)
- [Deploying to production (hosting)](#deploying-to-production-hosting)
- [Repository layout](#repository-layout)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [Security](#security)
- [License](#license)

---

## Feature highlights

- 🧭 **Four-role AI pipeline** — Plan → Research → Reason+Verify → Report ([ADR-0007](docs-v2/adr/0007-four-ai-roles.md)). Fewer surfaces to evaluate and secure than a swarm of agents.
- 🔎 **Evidence, not opinions** — every claim is backed by retrieved evidence with **source tiers (T1/T2/T3)** and provenance. No source, no claim.
- ⚖️ **Deterministic trust engine** — the verdict and **confidence band** (High / Medium / Low / Insufficient) are computed by a rubric from coverage, source quality, corroboration, and conflicts — **never chosen by the model** ([ADR-0010](docs-v2/adr/0010-qualitative-confidence.md)).
- 🧠 **Schema-validated explainability** — a Gemini-authored explanation (executive summary, key findings, unknowns, conflicts, recommendations) with **citation validation**: any hallucinated citation triggers a repair, then a deterministic fallback. The model _explains_ the verdict; it can never _change_ it.
- 🔬 **Epistemic labelling** — each evidence item is marked **FACT** or **INFERENCE**, with a fact/inference/conflict/unknown breakdown.
- 📡 **Live run streaming** — watch analysis progress in real time over **Server-Sent Events** (replays persisted events, then streams live).
- 🔗 **Shareable reports & outcomes** — publish a read-only public report (`/r/{token}`, token-scoped RLS) and capture the real-world outcome to close the loop.
- 🏢 **Multi-tenant from day one** — organizations, membership, **RBAC**, and PostgreSQL **row-level security (RLS)** enforced at the database.
- 💳 **Billing & plans** — provider-independent billing boundary with a plan catalog (**Free / Pro / Team / Enterprise**) and plan-based token-quota admission control (a Stripe adapter slots in behind the interface).
- 🛡️ **Safety substrate** — fail-closed **SSRF/egress guard**, a **trust boundary** that neutralizes prompt injection in retrieved content, output-schema enforcement at the LLM gateway, and PII redaction.
- 💰 **Cost governance** — per-run token accounting, per-run budgets, and per-tenant quotas.
- 🎨 **Production frontend** — a polished Next.js app (dark “intelligence” + light “professional” themes, ⌘K command palette, accessible, reduced-motion aware) with a print-to-PDF report.

---

## How it works

```mermaid
flowchart LR
    U[User decision] --> PLAN[Plan]
    PLAN --> RESEARCH[Research<br/>connectors → evidence]
    RESEARCH --> REASON[Reason + Verify<br/>claims vs evidence]
    REASON --> TRUST[Trust engine<br/>verdict + confidence band]
    TRUST --> EXPLAIN[Explain<br/>Gemini, schema + citation validated]
    EXPLAIN --> REPORT[Report + share + outcome]
```

The **api** serves the app and enqueues runs; the **worker** executes runs off a Redis queue with a crash-safe, resumable, stage-atomic state machine. A provider-agnostic **LLM gateway** sits in front of Google Gemini (with a deterministic **fake** provider for local dev and CI, so the whole flow runs with no API key and no spend).

---

## Why DecisionOS is different

A general-purpose AI chatbot is a brilliant improviser: it predicts a fluent answer from what it already absorbed during training. That is exactly the wrong tool for a decision where being **confidently wrong** is the worst outcome. DecisionOS is built the opposite way — as an **accountable decision system**, not a conversational one.

> **The core inversion:** in a normal LLM, the model *is* the answer. In DecisionOS, the model is a **witness and a writer** — it gathers and explains evidence — while the **verdict and the confidence are decided by deterministic code** the model cannot override.

### DecisionOS vs. a regular AI assistant

| | Regular AI chatbot | DecisionOS |
|---|---|---|
| **Where answers come from** | The model's trained memory — plausible-sounding recall | **Retrieved evidence**, gathered per-decision; no claim ships without a source |
| **Who decides the verdict** | The model — it also picks how confident to sound | A **deterministic trust engine** from coverage, source quality, corroboration & conflicts — the model can't change it |
| **Confidence** | A fluent tone, uncalibrated | Explicit **bands** (High / Medium / Low / **Insufficient**) — it will say _"not enough evidence"_ rather than guess |
| **Citations** | Often absent or **hallucinated** | **Validated** — every cited id must exist; a bad citation triggers a repair, then a deterministic fallback |
| **Fact vs. guess** | Blended into one confident paragraph | Each item labelled **FACT** or **INFERENCE**, with conflicts and unknowns surfaced |
| **Structure** | One prompt, one black-box reply | An auditable **4-role pipeline** (Plan → Research → Reason+Verify → Report), each stage persisted |
| **Adversarial input** | A malicious web page can hijack the prompt | A **trust boundary** neutralizes injected instructions; a fail-closed **SSRF/egress guard** governs fetches |
| **Quality** | Assumed; regressions ship silently | **Measured** — an evaluation golden-set gate blocks releases; real-world **outcomes** are captured to calibrate |
| **Accountability** | Ephemeral chat | Full **provenance & audit trail**, tenant **RLS**, RBAC, per-run cost budgets, shareable read-only reports |

### Where it's stronger

1. **Evidence before opinions.** Every conclusion traces to a source with a **tier (T1/T2/T3)** and provenance. If the evidence isn't there, DecisionOS says so instead of inventing it.
2. **The model can't grade its own homework.** Verdict and confidence are computed deterministically; the LLM only *explains* them. This removes the single biggest failure mode of AI advice — a fluent answer that's confidently wrong.
3. **Hallucinated citations can't survive.** Citation validation → one targeted repair → deterministic fallback means an unfounded citation never reaches the report.
4. **Honest about uncertainty.** An explicit **Insufficient-evidence** outcome is a first-class result, not a failure to paper over.
5. **Auditable, not a black box.** The four roles, every evidence item, every run event, and the cost of each stage are persisted and inspectable — you can see *why*, not just *what*.
6. **Secure by construction.** Retrieved content is treated as untrusted data (prompt-injection boundary), outbound fetches are SSRF-guarded, tenants are isolated at the database (RLS), and provider egress is allow-listed.
7. **It gets better with reality.** Outcome capture plus an evaluation regression gate create a closed quality loop — the system is scored against a golden set and against what actually happened.
8. **Provider-agnostic & cost-governed.** Gemini sits behind a gateway with a deterministic fake for dev/CI; per-run token budgets and per-tenant quotas keep spend bounded.

> **In one line:** regular AI optimizes for a convincing answer; DecisionOS optimizes for a *trustworthy* one — with the evidence, the reasoning, and the uncertainty all on the table.

---

## Tech stack

| Layer | Choice | Notes |
|-------|--------|-------|
| Backend | **Python 3.12 · FastAPI** (async, typed) | Modular monolith: one `app/` package, two entrypoints — `api` (`app.main:app`) + `worker` (`app.worker`) ([ADR-0001](docs-v2/adr/0001-modular-monolith.md), [ADR-0002](docs-v2/adr/0002-fastapi.md)) |
| Frontend | **Next.js 14 (App Router) · React 18 · TypeScript · Tailwind** | SSR/streaming, evidence-legible UI ([ADR-0003](docs-v2/adr/0003-nextjs.md)) |
| Database | **PostgreSQL 16 + JSONB + pgvector** | Relational + document + vector in one datastore ([ADR-0004](docs-v2/adr/0004-postgresql.md)); RLS for tenant isolation |
| Queue / cache | **Redis 7** | Run queue + ephemeral state |
| Object storage | **S3-compatible** (MinIO in dev) | Reports & artifacts |
| AI | **Google Gemini** via a provider-agnostic gateway | Deterministic **fake** provider for dev/CI ([ADR-0016](docs-v2/adr/0016-gemini-mvp-provider.md)) |
| Migrations | **Alembic** (forward-only, tested rollback) | Owner role migrates; runtime uses a non-privileged app role |
| Tooling | **Ruff · Mypy (strict) · import-linter · Pytest · pre-commit** | Enforced architecture boundaries + an eval regression gate |

---

## Project status

> **Implementation is well underway — the product runs end-to-end.** The architecture is **frozen** at **V2 Lean v2.0.0** ([blueprint-freeze.md](docs-v2/blueprint-freeze.md)); work proceeds milestone by milestone with an append-only [development log](docs-v2/development-log.md).

| Milestone | Scope | Status |
|-----------|-------|--------|
| **M0.1** | Repo, `api`+`worker` skeleton, health, logging, Docker, CI | ✅ Done |
| **M0.2** | Auth, org/membership, RBAC, RLS, DB schema | ✅ Done |
| **M1.1** | Property domain config + decision data model | ✅ Done |
| **M1.2** | 4-role pipeline, LLM gateway, connectors, run orchestration, SSE, sharing, outcomes, cost | ✅ Done |
| **M2 / M2.2** | Confidence bands, epistemic labelling, evaluation harness, schema-validated LLM explainability | ✅ Done |
| **M3 (partial)** | SSRF/egress guard, prompt-injection trust boundary, per-tenant token budget | ✅ Done |
| **M4 (partial)** | Billing abstraction + plan quotas, member invites, PDF-via-print, full production frontend | ✅ Done |
| **M3 / M4 (remaining)** | Real HTTP connectors + extraction, pgvector semantic recall, live Stripe, full PII/NER, notifications, E2E test suites | ⬜ Planned ([milestone-plans.md](docs-v2/milestone-plans.md)) |

A property decision runs the full journey today: **signup → decision → run → research/evidence → claims → verdict → explanation → report → outcome/share**, with tenant RLS, provenance, confidence bands, and a provider-agnostic LLM gateway.

---

## Quick start (local)

The fastest path is the full stack in Docker. It brings up the API, worker, web app, PostgreSQL (pgvector), Redis, and MinIO.

### Prerequisites

- **Docker** + **Docker Compose v2** (`docker compose`)
- Ports free on the host: **3000** (web), **8000** (API), **9000/9001** (MinIO)
- No AI key required — local dev uses the deterministic **fake** provider.

### 1. Configure

```bash
cp .env.example .env
```

Then edit `.env` and set the provider to the keyless fake so nothing calls Gemini:

```bash
DECISIONOS_LLM_PROVIDER=fake
```

> The default `.env.example` values (DB/Redis/MinIO URLs point at the compose service names, JWT secret, etc.) work as-is for local development. **Never commit `.env`.** To use real analysis later, set `DECISIONOS_LLM_PROVIDER=gemini` and `DECISIONOS_GEMINI_API_KEY=…` (server-side only).

### 2. Start the stack

```bash
docker compose up --build -d
```

### 3. Apply database migrations

Migrations are **not** auto-run. Apply the schema (this also creates the app role, RLS policies, and seeds connector sources):

```bash
docker compose exec api alembic upgrade head
```

### 4. Open the app

| Service | URL |
|---------|-----|
| **Web app** | http://localhost:3000 |
| **API health** | http://localhost:8000/v1/health/live |
| **API docs (OpenAPI/Swagger)** | http://localhost:8000/docs |
| **MinIO console** | http://localhost:9001 |

Sign up in the web app and run your first decision. With the fake provider the pipeline is fully deterministic — great for a first look with zero cost.

**Optional — deterministic end-to-end demo (no browser):**

```bash
docker compose exec api python -m scripts.demo
```

**Useful lifecycle commands:**

```bash
docker compose logs -f          # tail logs
docker compose ps               # service status
docker compose down             # stop (keeps volumes/data)
docker compose down -v          # stop and delete data volumes
```

> **Troubleshooting the web container:** in some sandboxed Docker environments the Next.js standalone build can render the auth shell (“Preparing your workspace…”) for public pages. If you hit that, run the frontend on your host instead (next section) — it talks to the same API.

---

## Alternative: run the app on your host

Preferred for active development (hot reload, fastest iteration). Run the **datastores** in Docker and the **backend + frontend** on your host.

### Prerequisites

- **Python 3.12+**, **Node.js 20+**, Docker (for datastores), and reachable **PostgreSQL + Redis**.

### Backend

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"           # requires Python 3.12+

make migrate                      # create schema, RLS, app role, seed sources
make api                          # terminal 1: API  → http://localhost:8000/docs
make worker                       # terminal 2: pipeline worker (consumes the run queue)
```

`make migrate`/`make api`/`make worker` read the `DECISIONOS_*` variables from your environment (or `.env`). Point `DECISIONOS_DATABASE_URL`, `DECISIONOS_DATABASE_MIGRATION_URL`, and `DECISIONOS_REDIS_URL` at your local PostgreSQL and Redis. Use `DECISIONOS_LLM_PROVIDER=fake` to avoid needing a key.

### Frontend

```bash
cd apps/web
cp .env.example .env.local        # set NEXT_PUBLIC_API_URL to your API origin + /v1
npm install
npm run dev                       # http://localhost:3000
```

> `NEXT_PUBLIC_API_URL` must point at the API’s **browser-visible** origin plus `/v1` (e.g. `http://localhost:8000/v1`). If port 3000 is taken, Next.js uses 3001 — add that origin to `DECISIONOS_CORS_ALLOW_ORIGINS` so API calls aren’t blocked by CORS.

### Common `make` targets

| Target | Does |
|--------|------|
| `make up` / `make down` | Start / stop the full Docker stack |
| `make migrate` / `make migrate-down` | Apply / roll back one migration |
| `make api` / `make worker` | Run the API / worker locally |
| `make web-dev` | Run the frontend dev server |
| `make demo` | Deterministic end-to-end demo (fake provider) |
| `make test` / `make lint` / `make fmt` / `make typecheck` | Backend quality gates |

---

## Configuration reference

All backend settings are prefixed `DECISIONOS_` and read by [`app/core/config.py`](app/core/config.py). Copy [`.env.example`](.env.example) to `.env` and fill in. **Never commit real secrets.**

| Variable | Purpose | Local default |
|----------|---------|---------------|
| `DECISIONOS_ENVIRONMENT` | `local` \| `preview` \| `production` | `local` |
| `DECISIONOS_LOG_LEVEL` / `DECISIONOS_LOG_JSON` | Logging level / structured JSON logs | `INFO` / `true` |
| `DECISIONOS_DATABASE_URL` | Runtime DB URL (**non-privileged app role**, `NOBYPASSRLS`) | `…decisionos_app@db:5432/decisionos` |
| `DECISIONOS_DATABASE_MIGRATION_URL` | Owner/migration DB URL (**Alembic only**) | `…decisionos@db:5432/decisionos` |
| `DECISIONOS_DB_APP_ROLE` / `DECISIONOS_DB_APP_PASSWORD` | App role the migrations create | `decisionos_app` |
| `DECISIONOS_REDIS_URL` | Redis (run queue + cache) | `redis://redis:6379/0` |
| `DECISIONOS_JWT_SECRET` | JWT signing secret — **set a strong value in prod** | `dev-insecure-change-me` |
| `DECISIONOS_ACCESS_TOKEN_TTL_SECONDS` / `…REFRESH…` | Token lifetimes | `900` / `2592000` |
| `DECISIONOS_COOKIE_SECURE` | Secure cookies (must be `true` over HTTPS) | `true` |
| `DECISIONOS_GOOGLE_CLIENT_ID` / `…SECRET` | Google OAuth/OIDC (server-side only) | _(empty)_ |
| `DECISIONOS_RATE_LIMIT_ENABLED` / `…AUTH_PER_MINUTE` / `…API_PER_MINUTE` | Rate limiting | `true` / `10` / `120` |
| `DECISIONOS_S3_ENDPOINT` / `…BUCKET` / `…ACCESS_KEY` / `…SECRET_KEY` | Object storage (MinIO in dev) | `http://minio:9000` / `decisionos-dev` / `minioadmin` |
| `DECISIONOS_LLM_PROVIDER` | `fake` (keyless, deterministic) or `gemini` | `gemini` — **set `fake` for local** |
| `DECISIONOS_GEMINI_API_KEY` | Gemini key (**server-side only**, from secret store) | _(empty)_ |
| `DECISIONOS_GEMINI_MODEL` / `…MODEL_REASONING` | Gemini models | `gemini-2.5-flash` / `gemini-2.5-pro` |
| `DECISIONOS_LLM_ALLOWED_PROVIDERS` | Egress allow-list (gateway refuses others) | `["fake","gemini"]` |
| `DECISIONOS_PII_REDACTION_ENABLED` | Redact PII before provider egress | `true` |
| `DECISIONOS_RUN_STAGE_TIMEOUT_SECONDS` / `…RUN_MAX_TOKENS` | Run orchestration + per-run budget | `120` / `200000` |
| `DECISIONOS_CORS_ALLOW_ORIGINS` | JSON array of allowed web origins | web dev origin(s) |
| `POSTGRES_USER` / `POSTGRES_PASSWORD` / `POSTGRES_DB` | Compose Postgres bootstrap | `decisionos` × 3 |
| `NEXT_PUBLIC_API_URL` | **Web** → API origin + `/v1` (browser-visible; no secrets) | `http://localhost:8000/v1` |

See [`.env.example`](.env.example) for the authoritative, commented list.

---

## Running the tests & quality gates

The backend enforces the same gates CI does ([.github/workflows/ci.yml](.github/workflows/ci.yml)):

```bash
make lint        # ruff check
make fmt         # ruff format
make typecheck   # mypy --strict
make test        # pytest (unit + integration; integration needs PostgreSQL + Redis)
lint-imports     # import-linter — architecture boundaries (5 contracts)
```

- **Import boundaries** are enforced (e.g. only `app.store`/`app.models` touch SQLAlchemy; the Google GenAI SDK may be imported _only_ by `app.llm_gateway`).
- An **evaluation regression gate** runs over a deterministic golden set (schema-compliance, verdict-consistency, hallucination, citation-correctness, injection resistance) and **blocks** on failure — a quality regression fails the build like a broken test.
- Frontend: `cd apps/web && npm run lint && npm run typecheck && npm run build`.

---

## Deploying to production (hosting)

DecisionOS is designed for a **right-sized, single-region managed setup** — no Kubernetes required ([docs-v2/13-devops.md](docs-v2/13-devops.md)).

### Provision

- **Managed PostgreSQL** with the **pgvector** extension, automated backups + PITR.
- **Managed Redis.**
- **S3-compatible** object storage.
- A **container host / PaaS** that can run two images with autoscaling.
- A **managed secrets store** (+ KMS).

### Build the two images

```bash
docker build -t decisionos-api:latest .              # backend (api + worker; one image)
docker build -t decisionos-web:latest \
  --build-arg NEXT_PUBLIC_API_URL=https://api.your-domain.com/v1 apps/web
```

Run the backend image twice: as **`api`** (`uvicorn app.main:app --host 0.0.0.0 --port 8000`) and as **`worker`** (`python -m app.worker`).

> `NEXT_PUBLIC_API_URL` is **baked at build time** for the web image — rebuild the web image if the API origin changes.

### Production configuration checklist

- [ ] `DECISIONOS_ENVIRONMENT=production`
- [ ] Strong `DECISIONOS_JWT_SECRET` (from the secret store)
- [ ] `DECISIONOS_COOKIE_SECURE=true` (serve everything over HTTPS/TLS)
- [ ] `DECISIONOS_DATABASE_URL` → the **app role** (`NOBYPASSRLS`); `DECISIONOS_DATABASE_MIGRATION_URL` → the **owner role** (Alembic only)
- [ ] Strong `DECISIONOS_DB_APP_PASSWORD`, real `DECISIONOS_REDIS_URL`, real `DECISIONOS_S3_*`
- [ ] `DECISIONOS_LLM_PROVIDER=gemini` + `DECISIONOS_GEMINI_API_KEY` (server-side secret)
- [ ] `DECISIONOS_CORS_ALLOW_ORIGINS` set to your web origin(s) only
- [ ] `DECISIONOS_RATE_LIMIT_ENABLED=true`
- [ ] (Optional) `DECISIONOS_GOOGLE_CLIENT_ID` / `…SECRET` for Google sign-in

### Migrate, then deploy

Run migrations **forward-only as a pre-deploy step**, then start `api` + `worker`:

```bash
alembic upgrade head          # from the api image, with production DECISIONOS_* env
```

Put the web app and API behind a **CDN + TLS**. Wire up structured JSON logs, metrics, error tracking, and tracing (`api → worker → gateway → connectors`). See [docs-v2/13-devops.md](docs-v2/13-devops.md) for the full topology, CI/CD, backups/DR, and observability guidance.

---

## Repository layout

```
app/                Python monolith — api (app.main:app) + worker (app.worker)
  ├── api/            HTTP layer (routers, deps) — the only caller of services
  ├── services/       Application services (the DB boundary)
  ├── store/          SQLAlchemy data access + engine/redis (sole DB caller)
  ├── models/         ORM models
  ├── domain/         Domain config (property intelligence)
  ├── pipeline/       Run orchestration + the 4-role pipeline
  ├── llm_gateway/    Provider-agnostic LLM gateway (Gemini + fake) — sole SDK caller
  ├── connectors/     Evidence connectors (stubs today; real HTTP in M3)
  ├── trust/          Deterministic confidence-band rubric
  ├── explain/        Schema + citation-validated LLM explanation
  ├── safety/         SSRF/egress guard + prompt-injection trust boundary
  ├── cost/           Token/cost accounting + budgets
  ├── billing/        Plan catalog + provider-independent billing boundary
  ├── eval/           Evaluation harness (golden-set regression gate)
  ├── core/           Config, logging, errors, middleware
  └── migrations/     Alembic migrations (schema + RLS + seeds)
apps/web/           Next.js 14 frontend (App Router, TS, Tailwind)
  ├── app/            Routes (landing, auth, dashboard, workspace, billing, /r/[token])
  ├── components/     Design system + domain components
  └── lib/            Typed API client, auth context, hooks
tests/              Backend test suite (unit + integration/E2E)
scripts/            demo.py (deterministic end-to-end demo)
eval_data/          Golden datasets
docker-compose.yml  Local stack: api, worker, web, db (pgvector), redis, minio
Dockerfile          Backend image — one image, two entrypoints (api / worker)
docs-v2/            Authoritative V2 Lean blueprint + ADRs + development-log.md
docs/               Original V1 blueprint (superseded archive)
```

The full target structure and package boundaries are in [docs-v2/15-folder-structure.md](docs-v2/15-folder-structure.md).

---

## Documentation

**Start here:** [`docs-v2/00-README.md`](docs-v2/00-README.md) — the blueprint index.

| To understand… | Read |
|----------------|------|
| Product direction | [Founder Decision Pack](docs-v2/founder-decision-pack.md) · [Vision & Product](docs-v2/01-vision-and-product.md) |
| The architecture | [Architecture](docs-v2/03-architecture.md) · [ADRs](docs-v2/adr/README.md) |
| The AI pipeline | [AI Pipeline](docs-v2/04-ai-pipeline.md) |
| Trust & explainability | [Trust & Explainability](docs-v2/06-trust-and-explainability.md) |
| How quality is enforced | [Decision Quality Specification](docs-v2/decision-quality-specification.md) · [Evaluation](docs-v2/07-evaluation-and-outcomes.md) |
| Safety & security | [Safety & Security](docs-v2/08-safety-and-security.md) |
| The API | [API Spec](docs-v2/11-api-spec.md) · `http://localhost:8000/docs` |
| Deploying it | [DevOps](docs-v2/13-devops.md) |
| What’s locked & how to change it | [Blueprint Freeze](docs-v2/blueprint-freeze.md) |
| What’s been built, milestone by milestone | [Development Log](docs-v2/development-log.md) · [CHANGELOG](CHANGELOG.md) |

---

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md), the [Code of Conduct](CODE_OF_CONDUCT.md), and the coding standards in [docs-v2/16-coding-standards.md](docs-v2/16-coding-standards.md).

- Run the quality gates locally (`make lint typecheck test` + `lint-imports`) before opening a PR — and install the hooks with `pre-commit install`.
- The architecture is **frozen**; any architectural change requires an **ADR** — see the [change-management process](docs-v2/blueprint-freeze.md#8-change-management-process-after-freeze).

## Security

Please report vulnerabilities **privately** per [SECURITY.md](SECURITY.md). Do not open public issues for security problems.

## License

Released under the [MIT License](LICENSE).

---

<div align="center">
<sub>DecisionOS — decision support, not licensed legal or financial advice.</sub>
</div>
