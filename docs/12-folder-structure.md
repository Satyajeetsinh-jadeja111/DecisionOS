# 12 — Folder Structure

## 12.1 Strategy
A **monorepo** (pnpm + Turborepo for JS, uv/Poetry for Python) so core, modules, frontend, and infra evolve together with shared tooling and atomic cross-cutting changes. Domain modules live in their own packages to enforce the "core is domain-agnostic" boundary.

## 12.2 Top-Level Layout

```
decisionos/
├── apps/
│   └── web/                     # Next.js frontend (App Router)
├── services/
│   ├── api/                     # FastAPI app: REST, orchestrator, billing, admin
│   └── worker/                  # Celery agent workers (may share code w/ api)
├── packages/                    # Shared libraries (installable, versioned)
│   ├── core-domain/             # Entities, evidence, KG models (domain-agnostic)
│   ├── ai-gateway/              # LLM/Tool gateway (provider routing, budgets, sanitization)
│   ├── agents/                  # Base agent framework + shared agents
│   ├── connectors/              # Data-source connector interface + implementations
│   ├── module-sdk/              # SDK to build decision modules
│   └── ui/                      # Shared React component library + design tokens
├── modules/                     # Pluggable decision modules (domain packages)
│   ├── property/                # First module (reference implementation)
│   ├── business/
│   └── agriculture/
├── infra/
│   ├── terraform/               # Cloud IaC (per-env)
│   ├── k8s/                     # Helm charts / Kustomize overlays
│   └── docker/                  # Base Dockerfiles
├── docs/                        # This blueprint + ADRs + runbooks
│   ├── adr/                     # Architecture Decision Records
│   └── runbooks/
├── tests/                       # Cross-service e2e / integration suites
├── scripts/                     # Dev & ops scripts
├── .github/workflows/           # CI/CD pipelines
├── docker-compose.yml
├── turbo.json
├── pyproject.toml / uv.lock
└── package.json / pnpm-workspace.yaml
```

## 12.3 Folder Responsibilities

| Path | Responsibility |
|------|----------------|
| `apps/web` | All user-facing UI; talks only to the API. No business logic beyond presentation. |
| `services/api` | HTTP surface, orchestrator, auth/RBAC, billing, admin, module registry. System of record access. |
| `services/worker` | Executes agent tasks from Celery; imports `agents`, `connectors`, `ai-gateway`. |
| `packages/core-domain` | Pure domain models (Decision, Evidence, Claim, KG). No framework/vendor deps. |
| `packages/ai-gateway` | Single choke point for all LLM/tool calls: routing, retries, budgets, prompt-injection sanitation, cost accounting, audit. |
| `packages/agents` | `BaseAgent`, planner/reasoning/review/writer, shared prompt utilities. |
| `packages/connectors` | Uniform connector interface + per-source adapters (maps, weather, registry…). License/rate-limit metadata. |
| `packages/module-sdk` | Contracts + helpers to author a module (intake schema, entities, agents, scoring, report template). |
| `packages/ui` | Design tokens + shared components (VerdictBadge, ConfidenceMeter…) in Storybook. |
| `modules/*` | Each a self-contained decision domain; registered at startup; **cannot import from other modules**. |
| `infra/*` | Terraform, K8s, Docker. Reviewed like code. |
| `docs/adr` | One ADR per significant decision (supersedes the "open decisions" list as they're resolved). |
| `tests` | Cross-cutting e2e (Playwright) + integration harnesses; unit tests live beside code. |

## 12.4 Service-Internal Layout (`services/api`)

```
services/api/app/
├── main.py                # FastAPI app factory
├── api/                   # Routers grouped by resource (auth, decisions, runs, billing…)
├── core/                  # Config, security, deps, RLS context, error handlers
├── domain/                # Use-cases / services (business logic, no HTTP)
├── models/                # SQLAlchemy models
├── schemas/               # Pydantic request/response models
├── repositories/          # DB access (incl. GraphRepository interface)
├── orchestrator/          # Run lifecycle, DAG, checkpoints
├── worker/                # Celery app + task definitions
├── integrations/          # Stripe, email, external clients
└── migrations/            # Alembic
```

## 12.5 Module Layout (`modules/property`)

```
modules/property/
├── module.py              # Registration: intake_schema, entities, agents, scoring, template, outcomes
├── agents/                # Module-specific agent configs/prompts (reuse base agents)
├── entities.py            # Property-specific graph entities
├── scoring.py             # Evidence -> confidence -> verdict logic
├── report_template/       # Report structure/sections
└── tests/
```

## 12.6 Boundary Rules (enforced in CI)
- `core-domain` depends on nothing internal (leaf).
- `modules/*` depend on `module-sdk` + `core-domain` only — never on each other, never on `services/*`.
- All model/tool calls go through `ai-gateway` — direct provider SDK imports elsewhere are lint-blocked.
- `apps/web` never imports server/domain packages directly.
