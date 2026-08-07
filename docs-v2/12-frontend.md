# 12 — Frontend (V2 Lean)

## 12.1 Stack & principles
- **Next.js + React + TypeScript + Tailwind**, headless accessible primitives (Radix).
- Server Components for data; TanStack Query for client cache; minimal local state.
- **SSE** for live run progress.
- **Trust & explanation are the UI's job #1** — the interface must make evidence, confidence, and reasoning legible at a glance.
- Calm, credible, "evidence-grade" aesthetic.

## 12.2 Screen inventory (V2 — small on purpose)

```mermaid
flowchart LR
    AUTH[Auth] --> DASH[Dashboard / My decisions]
    DASH --> NEW[New Property Decision - intake]
    NEW --> RUN[Run progress - live stages]
    RUN --> REPORT[Report - explainable]
    REPORT --> EVID[Evidence view]
    REPORT --> SHARE[Share / Export]
    REPORT --> OUTCOME[Outcome feedback]
    DASH --> SETTINGS[Settings / Billing]
    DASH --> ADMIN[Admin - internal]
```

### Dashboard
List of the user's property decisions with verdict + **band chip**; "New decision" CTA; empty state guides the first report.

### New Property Decision (intake)
Address field with autocomplete + disambiguation; optional budget/intent/notes. Confirms the resolved property before running. Only Property-relevant fields (driven by the domain config).

### Run progress
Live **stage tracker** (Plan → Research → Reason+Verify → Report) with per-connector chips going live/failed and a running cost indicator. Honest — never fakes progress. Cancelable.

### Report (the core screen)
The explainable report rendered with all sections: **Recommendation (verdict + band + reason)**, **Why**, **Why not**, **Evidence**, **Conflicting evidence**, **Assumptions**, **Unknowns**, **Risks**, **Next actions**. Every claim is a **citation link** to its evidence. A **Trust panel** shows the six signals.

### Evidence view
Sourced facts as rows: statement, **source-tier badge**, **freshness**, corroboration count, license, link to raw snapshot. Conflicts grouped and highlighted.

### Share / Export
Revocable public share link (`/r/{token}`, read-only) and PDF export. Exports honor source licensing ([10](10-connectors.md)).

### Outcome feedback
Lightweight prompts ("Did you follow this? How did it go? Would you decide the same?") shown post-report and via later follow-up. Optional, non-blocking ([07](07-evaluation-and-outcomes.md)).

### Settings / Billing
Profile, security (sessions), org/members, plan + usage meters (Stripe portal).

### Admin (internal)
Usage, **quality dashboards** (eval metrics, hallucination rate), **human-review queue**, connector health, audit log ([07](07-evaluation-and-outcomes.md), [10](10-connectors.md)).

## 12.3 Core components
`VerdictBadge`, `ConfidenceBandChip`, `TrustPanel`, `SourceTierBadge`, `FreshnessTag`, `EvidenceRow`, `ClaimCard` (with supports/contradicts), `StageTracker`, `CostIndicator`, `CitationLink`, `ConflictCallout`, `OutcomePrompt`, `EmptyState`. Documented in Storybook.

## 12.4 Confidence & trust in the UI
- Band shown as **color + icon + label** (never color alone — a11y).
- One-line band reason always present.
- "Insufficient evidence" is a distinct, prominent state that explains what's missing — not a scary error, an honest answer.

## 12.5 Dark mode, mobile, accessibility
- Dark mode via CSS variables + `data-theme`; both themes contrast-checked.
- Responsive-first (PWA); tables become cards on mobile.
- **WCAG 2.2 AA:** semantic HTML + Radix, full keyboard nav, visible focus, live-region run-progress announcements, `prefers-reduced-motion`, alt text.

## 12.6 States
Every async surface has explicit loading / empty / partial / error states with honest copy — mirroring the failure states in [02](02-prd.md §2.8). Partial runs show what was missing and its Trust impact.

---
### Why / Alternatives / Trade-offs / Migration
- **Why so few screens:** the report screen is where trust is won; we polish it, not breadth.
- **Alternatives:** rich collaboration/maps/timeline now (V1) — deferred (maps is P2).
- **Trade-offs:** fewer power-user features early.
- **Migration:** component library + tokens scale to Team/Enterprise surfaces without a redesign.
