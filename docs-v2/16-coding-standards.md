# 16 — Coding Standards (V2 Lean)

Unchanged in spirit from V1 — quality standards don't get "lean." Summarized here; the emphasis additions are the AI-specific rules.

## 16.1 General
- Clarity over cleverness; typed everywhere; small pure functions; side effects at the edges.
- **Fail loud, never fake.** No silent excepts; never fabricate data to satisfy a type or a verdict.
- 12-factor config; secrets from env/secret store only.
- Every public function: docstring/JSDoc + a test.

## 16.2 Python / FastAPI
- **3.12+**, `uv`, `ruff` (format+lint), `mypy --strict`. Line length 100.
- Layering: **router → domain service → repository (`store`)**; routers thin; no business logic in routers.
- Pydantic v2 at I/O boundaries; never expose ORM models directly.
- Async I/O throughout; no blocking calls in the event loop.
- Errors via a custom hierarchy → central handlers → RFC-9457 `problem+json`.
- Parameterized queries only; the `store` package is the sole DB caller and always sets RLS context.

## 16.3 React / TypeScript
- TS `strict`; no `any`. Function components + hooks; Server Components for data.
- Server state via TanStack Query; typed API client generated from OpenAPI.
- Tailwind + design tokens; no hardcoded colors (theme + a11y).
- Accessibility built in (Radix, keyboard, `prefers-reduced-motion`).

## 16.4 Testing
- Pyramid: many unit, fewer integration, few e2e (Playwright).
- `pytest` + `pytest-asyncio`; ephemeral Postgres (testcontainers) for integration.
- **Deterministic tests only** — no arbitrary sleeps; poll for conditions.
- Never test mock behavior; never add test-only methods to production classes.
- **Eval tests are first-class** ([07](07-evaluation-and-outcomes.md)): golden-set regression runs in CI and gates merges.

## 16.5 AI-specific rules (emphasis)
- **All** model/tool access only through `llm_gateway` (lint-enforced).
- Treat every fetched/external content as **untrusted data**; it passes `safety` sanitization before use.
- **Validate every model output** against a schema before acting on it.
- **No claim without evidence** is a code invariant in `explain`, not a guideline.
- The **confidence band is computed by `trust`**, never chosen by a model.
- Every model/connector call logs `run_id`, tokens, latency, cost ([09](09-cost-governance.md)).
- No PII in third-party prompts unless explicitly allowed and documented ([08](08-safety-and-security.md)).

## 16.6 Documentation
- **ADRs** in `docs/adr/` for every significant decision (context → decision → consequences).
- READMEs per package; API docs from OpenAPI; Storybook for UI; runbooks for ops.
- Comments explain **why**, not what.

## 16.7 Git
- Trunk-based; short-lived branches → PR → squash-merge.
- **Conventional Commits** (`feat/fix/refactor/test/docs/chore`) → automated changelog + semver.
- Small, single-purpose PRs; green CI (lint + type + tests + **eval regression** + scans) + review required; no direct pushes to `main`.

---
### Why / Alternatives / Trade-offs / Migration
- **Why keep standards strict:** trust/safety demand it; sloppy code here directly harms the product's core promise.
- **Trade-offs:** slightly slower per-PR throughput than "move fast/break things" — correct for a trust product.
- **Migration:** none needed; these standards carry unchanged into the platform era.
