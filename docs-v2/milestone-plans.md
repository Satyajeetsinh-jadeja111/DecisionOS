# DecisionOS — Execution Plans (M2 → M4) + Design System v2

Status: **planning** (not yet implemented). This document plans the remaining
roadmap milestones on top of the shipped MVP (M0 + M1 + the web app) and specifies
the **Design System v2** ("Obsidian & Champagne") theme now applied to `apps/web`.

Architecture stays frozen at **V2 Lean v2.0.0**; each milestone follows the standing
process — **PLAN → approval → implement in batches → verify every gate → one
conventional commit → stop**. No existing milestone commit is modified.

Roadmap source of truth: [`14-roadmap.md`](14-roadmap.md). Done today: **M0, M1**
(pipeline returns evidence + verdict + basic report end-to-end) + a real frontend.
Remaining: **M2, M3, M4.**

---

## M2 — Trust + Explainability + Evaluation

**Goal:** every report is fully explainable and every verdict carries a
**rubric-computed confidence band**; a regression **eval gate** blocks quality drops
in CI.

### Scope / deliverables
1. **Trust Layer (`app/trust`) — bands by rubric.** Deterministic band computation
   from signals already produced by the pipeline: critical-coverage ratio,
   corroboration (multi-source agreement per checklist item), source-tier weighting,
   evidence freshness, and contradiction count → `high | medium | low | insufficient`.
   Persists `report_run.confidence_band` + a `trust_signals` breakdown. Rubric is
   code-owned and unit-tested (thresholds documented in an ADR); the model never sets
   the band.
2. **Explainability Layer (`app/explain`) — all report sections, LLM-authored.**
   Upgrade the Reporter from the M1.2 basic deterministic assembly to full
   template-constrained LLM generation for every domain `report_section`
   (recommendation / why / why-not / evidence / conflicting-evidence / assumptions /
   unknowns / risks / next-actions), each grounded in persisted claims+evidence with
   inline provenance (no unsupported statements). Output validated against a strict
   schema via the gateway; a deterministic fallback remains if validation fails.
3. **Semantic recall (`evidence.embedding` + pgvector/HNSW).** Add the deferred
   embedding column + HNSW index (migration; requires the pgvector image in
   dev/CI — currently deferred per ADR-0018/D-3). Embeddings via the gateway
   (Gemini embeddings) behind the provider boundary; used to dedupe/cluster evidence
   and retrieve related prior findings.
4. **Evaluation subsystem (`app/eval`).** Replace the eval-gate stub with a real
   golden-set harness: curated property cases with expected verdict bands + required
   claims; **regression** (verdict/band deltas), **hallucination checks** (every
   report claim must map to persisted evidence), and **coverage** assertions. Wire it
   as a blocking CI gate.

### Data-model / API
- `report_run.confidence_band` populated; `trust_signals` expanded. `evidence.embedding vector`
  + `idx_evidence_embedding` HNSW (new migration). No breaking changes to existing
  columns. New read fields surface through existing `GET /runs/{id}` and report
  endpoints; the web app already renders `confidence_band` (shows "not scored yet"
  until this lands) and all report sections.

### ADRs
- ADR-00xx **Confidence-band rubric** (inputs, thresholds, why deterministic).
- ADR-00xx **Evaluation harness + gate** (golden-set format, metrics, thresholds).
- Update ADR-0006 (pgvector now activated) + ADR-0018 (embedding no longer deferred).

### Acceptance
Reports are fully explainable with provenance on every section; bands computed by
rubric and shown in the UI; eval regression + hallucination gate runs in CI and can
fail a build; all existing gates stay green (ruff / mypy --strict / import-linter /
pytest / migration up-down-up).

### Risks / mitigations
- **pgvector availability** (currently unpullable offline) → CI uses the
  `pgvector/pgvector` image; keep the tolerant-extension guard so non-pgvector dev DBs
  still migrate (embedding features simply disabled there).
- **LLM section hallucination** → strict schema + post-hoc claim→evidence check in the
  eval gate; deterministic fallback.

### Out of scope (later)
Real external connectors, cost/quota enforcement, billing.

---

## M3 — Safety + Cost Governance + Connectors + Outcomes

**Goal:** production-grade safety + cost controls, real data sources, and a closed
outcome-feedback loop.

### Scope / deliverables
1. **AI Safety subsystem (`app/safety`, expand).** Prompt-injection controls
   (instruction/data separation, output-schema hard-fail, tool-arg allowlists),
   comprehensive PII handling (NER-based redaction beyond the current regex set),
   HTML/script stripping of fetched content, and per-provider egress endpoint pinning
   (the Gemini endpoint specifically). Security tests for each control.
2. **Cost Governance (`app/cost`, expand).** Per-tenant + per-run budgets and
   **admission control** (reject/queue at quota — the `402` path), model-tier routing
   policy (Flash vs Pro by purpose/cost), response caching, and usage roll-ups for an
   admin usage view. Budgets enforced at the gateway, not just per-run tokens.
3. **Real connectors (→ 5–8).** Replace deterministic stubs with real HTTP connectors
   behind the existing `Connector` protocol, each with the **SSRF / egress
   allow-list** ([08 §A.4]), license/tier metadata, timeout/retry, freshness, and a
   **retrieve-then-extract** step (LLM extraction of raw content → structured
   evidence). Connector **health monitoring** + graceful degradation to
   `source_unavailable`.
4. **Outcome feedback loop.** Beyond capture: aggregate outcomes vs verdicts into a
   calibration signal feeding the Trust rubric + eval set (did "buy" decisions pan
   out?), surfaced in an admin quality view.

### Data-model / API
- Tenant budget/quota tables; usage roll-up tables/materialized views; connector
  health/status. `POST /decisions/{id}/runs` returns `402` when over quota (already
  typed in the API spec + web error states). Admin endpoints
  (`/admin/usage`, `/admin/quality`) implemented.

### ADRs
- ADR-00xx **Safety subsystem** (injection model, PII/NER, egress pinning).
- ADR-00xx **Cost governance** (budgets, admission control, tier routing, caching).
- ADR-00xx **Real connector framework** (SSRF guard, extraction, health).

### Acceptance
Injection/PII controls live + tested; budgets enforced (over-quota → 402); 5–8 real
connectors return attributed evidence with health monitoring; outcomes captured and
feeding calibration. Security negative tests + all standard gates green.

### Risks / mitigations
- **External source credentials/availability** → each real connector ships with a
  deterministic mock path for offline/CI (same pattern as M1.2 stubs); production
  adapter kept correct + documented; degrade to unavailable, never fake.
- **Cost of real LLM extraction in tests** → tests use the fake provider; only opt-in
  smoke tests hit real providers.

### Out of scope (later)
Billing/payments, launch polish.

---

## M4 — Polish + Billing + Launch readiness

**Goal:** users can pay, run within quota, share/export, and the product is
launch-quality.

### Scope / deliverables
1. **Billing + quotas** (Stripe): plans, checkout/portal, webhook → plan/quota sync;
   quota enforcement joined to M3 admission control. `GET /billing`,
   `/billing/checkout`, `/billing/portal`, `/webhooks/stripe`.
2. **Report export** (PDF) + polished public share (branding, expiry UI), building on
   the existing share tokens.
3. **Frontend polish:** organization/member management UI (invite/role — API exists),
   notification center wired to run/outcome events, full command-palette actions,
   the remaining "soon" sections (backed by M2/M3 endpoints), light-mode QA, mobile
   passes, and an automated test suite (**Vitest** component + **Playwright** E2E for
   the critical flows).
4. **Launch readiness:** performance budget (Lighthouse 90+ where practical),
   accessibility audit, security review, quality-metric dashboard green.

### Acceptance
Pay → run within quota → share/export works; org/member + notifications live;
Vitest + Playwright suites pass in CI; a11y + perf + security gates green.

### Risks / mitigations
- **Stripe in CI** → webhook/signature tests use Stripe fixtures; no live charges in
  tests. **PDF fidelity** → server-side render from the existing report content model.

---

## Design System v2 — "Obsidian & Champagne"

The web app moved off the navy/blue theme to a warm, premium, **non-blue** identity:
**warm obsidian + champagne gold + jade**. Trust, precision, depth, calm — modern, not
dated. Implemented via CSS-variable tokens in `apps/web/app/globals.css`
(dark default + intentional light mode) and a **real animated WebGL "Decision Core"**
(React Three Fiber) with an SVG/CSS fallback for reduced-motion / no-WebGL.

### Full palette

**Dark (default) — "Obsidian Intelligence"**

| Token | Hex | Role |
|---|---|---|
| `--bg` | `#09090B` | app background (warm obsidian — no blue) |
| `--bg-2` | `#100F12` | recessed / gradient base |
| `--surface` | `#171519` | cards / panels |
| `--elevated` | `#201D22` | raised surfaces / inputs |
| `--text` | `#F7F5F1` | primary text (warm white) |
| `--muted` | `#AAA399` | secondary text |
| `--faint` | `#787269` | metadata / hairline text |
| `--border` | warm gray @ 10% | hairline borders |
| **`--gold`** | `#E8C580` | **primary / decision / high-confidence** (champagne) |
| `--gold-soft` | `#F4DBA5` | gold hover / highlight |
| **`--blue`** (jade) | `#54C2B0` | interactive / information (the non-blue accent) |
| **`--cyan`** (mint) | `#70D8C2` | live / real-time / SSE activity |
| `--success` | `#5EC696` | validated / healthy |
| `--warning` | `#E4AA60` | caution (amber) |
| `--danger` | `#E26E6E` | risk / destructive (garnet) |

**Light — "Warm Paper"**

| Token | Hex |
|---|---|
| `--bg` / `--bg-2` | `#F4F1E9` / `#FAF8F2` (warm ivory) |
| `--surface` / `--elevated` | `#FFFEFB` / `#FAF8F2` |
| `--text` / `--muted` / `--faint` | `#1C1712` / `#5C544A` / `#847B70` |
| `--gold` / `--gold-soft` | `#A68034` / `#C49C58` (deeper for AA contrast) |
| `--blue` (jade) / `--cyan` | `#148A78` / `#109480` |
| `--success` / `--warning` / `--danger` | `#1E8E60` / `#A87228` / `#C44444` |

**Semantics:** gold = decision / primary action / high confidence (used sparingly);
jade = interactive & information; mint = live/real-time; green = validated; amber =
caution; garnet = risk. Backgrounds carry soft gold + jade radial glows over obsidian
for depth (no flat panels).

### Typography
Inter (UI) · **Instrument Serif** (editorial headings, report titles, decision
statements) · JetBrains Mono (tabular numbers, code). Loaded with robust local
fallbacks.

### 3D Decision Core
Real WebGL via **react-three-fiber + drei**: a champagne crystalline icosahedron with
a living distort material, emissive jade/gold nodes orbiting on tilted rings,
sparkles, and status-driven color/speed (`idle | running | success | warning |
error`). Code-split (loads only where a core renders), **SSR-safe**, and **falls back
to the SVG core** under `prefers-reduced-motion` or without WebGL.

### Depth & motion
Layered radial-gradient backgrounds, hairline borders, soft glass panels, restrained
motion (150/220/350/500–800ms), and micro-interactions — all disabled under
`prefers-reduced-motion`.

### Roadmap for the design system (with M4 polish)
Component-library completion (drawer, popover, data-table, toast center), motion
system pass (Framer Motion where it adds comprehension), evidence-network graph
visualization, and the a11y/perf audits land with **M4**.
