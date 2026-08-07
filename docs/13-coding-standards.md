# 13 — Coding Standards

## 13.1 General
- **Clarity over cleverness.** Code is read far more than written.
- **Typed everywhere.** Python type hints + `mypy --strict`; TypeScript `strict`.
- **Small, pure functions**; side effects at the edges.
- **Fail loud, never fake.** No silent excepts; never fabricate data to satisfy a type/flow.
- **Twelve-factor:** config from env; no secrets in code.
- **Every public function has a docstring/JSDoc** and a test.

## 13.2 Python
- **Version:** 3.12+. **Package manager:** uv (or Poetry). **Format/lint:** `ruff` (format + lint). **Types:** `mypy --strict`.
- **Style:** PEP 8 via ruff; line length 100; `snake_case` functions/vars, `PascalCase` classes, `UPPER_SNAKE` constants.
- **Imports:** absolute within packages; sorted by ruff/isort.
- **Errors:** custom exception hierarchy; never bare `except:`; wrap external errors with context.
- **Data:** Pydantic v2 for I/O boundaries; dataclasses/attrs for internal value objects.
- **Async:** async I/O throughout the API; no blocking calls in the event loop (offload to workers/executors).
- **No raw SQL string building** — parameterized queries / SQLAlchemy only.

```python
async def start_run(decision_id: UUID, *, depth: RunDepth, actor: Principal) -> DecisionRun:
    """Create and enqueue a decision run. Raises QuotaExceeded, PermissionDenied."""
    await authz.require(actor, Permission.RUN_CREATE, decision_id)
    await billing.assert_quota(actor.org_id)
    run = await runs.create(decision_id, depth=depth, org_id=actor.org_id)
    await orchestrator.enqueue(run.id)
    return run
```

## 13.3 FastAPI
- **Layering:** router (HTTP) → domain service (logic) → repository (data). Routers stay thin; no business logic in routers.
- **Dependency injection** via `Depends` for auth principal, DB session, RLS context.
- **Schemas:** separate Pydantic models for request vs response; never expose ORM models directly.
- **Errors:** central exception handlers → RFC-9457 `problem+json`.
- **Validation** at the boundary; trust nothing from the client.
- **Idempotency** on mutating endpoints where relevant; async jobs return `202` + resource URL.
- **OpenAPI** kept accurate (it's the contract); examples on schemas.

## 13.4 React / TypeScript
- **TS `strict`**; no `any` (use `unknown` + narrowing). Explicit return types on exported functions.
- **Components:** function components + hooks; Server Components for data, Client Components only when interactive.
- **State:** server state via TanStack Query; local UI via Zustand/`useState`; avoid prop-drilling with composition/context.
- **Naming:** `PascalCase` components, `camelCase` hooks (`useX`), colocated files.
- **Styling:** Tailwind + design tokens; no hardcoded colors (use tokens for theme/a11y).
- **Accessibility:** semantic elements, Radix primitives, keyboard support, `prefers-reduced-motion`.
- **Data fetching:** typed API client generated from OpenAPI; no untyped `fetch` sprinkled in components.

```tsx
export function VerdictBadge({ verdict, confidence }: VerdictBadgeProps): JSX.Element {
  const tone = verdictTone(verdict); // maps to positive/caution/negative token
  return (
    <span className={cn("badge", tone)} role="status" aria-label={`${verdict}, ${confidence}% confidence`}>
      <VerdictIcon verdict={verdict} aria-hidden /> {verdict} · {confidence}%
    </span>
  );
}
```

## 13.5 Testing
- **Pyramid:** many unit, fewer integration, few e2e.
- **Python:** `pytest` + `pytest-asyncio`; factory fixtures; `httpx` for API tests; testcontainers/ephemeral Postgres for integration.
- **Frontend:** Vitest + React Testing Library (behavior, not implementation); Playwright for e2e.
- **AI/agents:** golden-set evals per module; deterministic tests mock the gateway; contract tests for connectors; a spot-audit pipeline for live quality.
- **Coverage:** meaningful threshold (e.g. 80% on domain/services) — coverage is a floor, not a goal.
- **Rules:** never test mocks' behavior; never add test-only methods to production classes; tests must be deterministic (no arbitrary sleeps — poll for conditions).

## 13.6 Documentation
- **ADRs** in `docs/adr/` for every significant decision (context → decision → consequences).
- **READMEs** per package/service (purpose, run, test).
- **API docs** auto-generated from OpenAPI; **Storybook** for UI components.
- **Runbooks** for on-call ops in `docs/runbooks/`.
- Docstrings/JSDoc on public interfaces; comments explain *why*, not *what*.

## 13.7 Git Conventions
- **Trunk-based:** short-lived feature branches → PR → squash-merge to `main`.
- **Branches:** `feat/…`, `fix/…`, `chore/…`, `docs/…`.
- **Commits:** [Conventional Commits](https://www.conventionalcommits.org) (`feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `chore:`) → enables automated changelog + semver.
- **PRs:** small, single-purpose, description + linked issue; green CI + review + code-owners required; no direct pushes to `main`.
- **Releases:** semantic versioning; tags trigger deploy pipeline.

## 13.8 Quality Gates (CI-enforced)
`ruff` + `mypy` + `eslint` + `tsc` + tests + coverage + security scans (`pip-audit`, `npm audit`, Trivy, gitleaks) + SBOM + OpenAPI lint. A red gate blocks merge — no exceptions without a documented waiver.

## 13.9 AI-Specific Coding Rules
- All model/tool access **only** through `ai-gateway` (lint rule blocks direct provider SDK imports elsewhere).
- All agent outputs validated against schemas before use; treat fetched content as untrusted data.
- Every external LLM/tool call records `run_id`, tokens, latency, and cost.
- No PII in prompts to third-party providers unless explicitly allowed and documented.
