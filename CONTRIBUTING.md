# Contributing to DecisionOS

Thank you for your interest in DecisionOS! This document explains how to contribute effectively. Please read it — and the [Code of Conduct](CODE_OF_CONDUCT.md) — before you start.

> **Current phase:** the project is in **pre-implementation** ([blueprint-freeze.md](docs-v2/blueprint-freeze.md)). Most contributions right now are to **documentation and architecture** (via ADRs). Application-code guidance below applies once Sprint 0 begins.

---

## Ground rules

- Be respectful and constructive (see the [Code of Conduct](CODE_OF_CONDUCT.md)).
- Keep the [product principles](docs-v2/founder-decision-pack.md#7-product-principles) in mind: *evidence over opinions, trust over speed, simple before scalable.*
- **Do not add features outside the frozen scope** ([Founder Decision Pack §6](docs-v2/founder-decision-pack.md)). Out-of-scope ideas go to the roadmap, not the MVP.
- **No undocumented architectural changes.** Anything that alters a locked decision requires an ADR (see below).

## How to contribute

1. **Find or open an issue** describing the change. For anything non-trivial, discuss before building.
2. **Fork / branch** from `main` using a descriptive name: `feat/…`, `fix/…`, `docs/…`, `chore/…`, `refactor/…`, `test/…`.
3. **Make your change** following the standards below.
4. **Open a Pull Request** — small, single-purpose, with a clear description and linked issue.
5. **Pass CI + review.** At least one maintainer approval and green CI are required. No direct pushes to `main`.

## Proposing an architectural change (ADR process)

An *architectural change* = altering a locked decision, the data model, a package boundary, an external dependency, a security/tenancy control, or the quality bar.

1. Add a new ADR in [`docs-v2/adr/`](docs-v2/adr/README.md) (status `Proposed`) using the standard format: **Status · Context · Decision · Alternatives · Consequences · Future Migration**.
2. Include *why now*, trade-offs, and rollback/migration impact.
3. Get maintainer approval; on acceptance, mark it `Accepted`, supersede the old ADR, update affected docs in the same PR, and bump the architecture version.

Full details: [Blueprint Freeze §8](docs-v2/blueprint-freeze.md#8-change-management-process-after-freeze).

## Coding standards (once code exists)

Follow [docs-v2/16-coding-standards.md](docs-v2/16-coding-standards.md). Highlights:

- **Python:** 3.12+, `ruff` (format + lint), `mypy --strict`, async I/O, Pydantic v2 at boundaries.
- **TypeScript/React:** `strict` mode, function components, TanStack Query, Tailwind + design tokens.
- **Typed everywhere; fail loud, never fabricate data.**
- **All model/tool calls go through `llm_gateway`; all DB access through `store`** (lint-enforced boundaries).
- **Every claim links to evidence; the confidence band is computed by `trust`, never by a model.**

## Testing

- Write tests with your change (unit + integration as appropriate). See [docs-v2/16-coding-standards.md](docs-v2/16-coding-standards.md).
- **Deterministic tests only** — no arbitrary sleeps; poll for conditions.
- **Evaluation regression is a release gate** — changes to prompts, the pipeline, the trust rubric, connectors, or safety must pass the golden-set regression ([Decision Quality Spec §7](docs-v2/decision-quality-specification.md)).

## Commit messages

We use [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(optional scope): <description>

feat(api): add report share endpoint
fix(trust): correct band when a critical item is stale
docs(adr): add ADR-0016 for chosen LLM provider
```

Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `perf`, `ci`, `build`. This enables an automated [CHANGELOG](CHANGELOG.md) and semantic versioning.

## Pull request checklist

- [ ] Scoped to a single purpose; linked to an issue.
- [ ] Within frozen scope (or accompanied by an accepted ADR).
- [ ] Typed, documented, and tested.
- [ ] CI green (lint + typecheck + tests + eval-gate + security scans).
- [ ] Docs updated if behavior/architecture changed.
- [ ] No secrets committed.

## Reporting bugs & security issues

- **Bugs:** open an issue with reproduction steps and expected vs actual behavior.
- **Security vulnerabilities:** **do not** open a public issue — follow [SECURITY.md](SECURITY.md).

## License

By contributing, you agree that your contributions are licensed under the [MIT License](LICENSE).
