# 8 — Frontend

## 8.1 Stack & Principles
- **Next.js 15 (App Router) + React 19 + TypeScript**, **Tailwind CSS** + a headless component layer (Radix) for accessible primitives.
- **State:** Server Components for data, TanStack Query for client cache, Zustand for local UI state.
- **Streaming:** SSE for live run progress; optimistic UI where safe.
- **Design system first:** tokens (color, type, spacing, radius, elevation) drive every screen; dark mode is a token flip, not a re-skin.
- **Feel:** calm, trustworthy, "evidence-grade" — think Linear/Notion restraint with data-density when needed.

## 8.2 Design Tokens (illustrative)
| Token | Light | Dark |
|-------|-------|------|
| `--bg` | #FFFFFF | #0B0D10 |
| `--surface` | #F7F8FA | #14181D |
| `--text` | #0B0D10 | #E7EAEE |
| `--accent` | #3B5BFF | #6C86FF |
| `--positive` | #1FA971 | #37D399 |
| `--caution` | #D99A00 | #F5B942 |
| `--negative` | #D64545 | #FF6B6B |

Verdict colors map to `positive/caution/negative` consistently everywhere confidence is shown.

## 8.3 Screen Inventory

```mermaid
flowchart LR
    LOGIN[Auth] --> DASH[Dashboard]
    DASH --> WS[Workspace / Projects]
    WS --> DEC[Decision Page]
    DEC --> RUN[Run / Live Progress]
    RUN --> EVID[Evidence Explorer]
    RUN --> REP[Report]
    DEC --> MAP[Maps View]
    DEC --> TL[Timeline / History]
    DEC --> SIM[Simulation]
    DASH --> COLLAB[Team / Collaboration]
    DASH --> SET[Settings]
    SET --> BILL[Billing]
    DASH --> ADMIN[Admin]
```

### Dashboard
Overview of recent decisions, run status, credits/quota, and quick "New Decision". Cards show verdict + confidence chip. Empty state guides first decision.

### Workspace / Projects
Left nav of projects; grid/list of decisions with filters (module, status, verdict, date). Bulk actions (Editor+).

### Decision Page
Intake (module-driven form from `intake_schema`), decision header (subject, location), tabs: **Overview · Evidence · Reasoning · Report · Maps · Timeline · Simulations**. Prominent **verdict + confidence** with methodology tooltip.

### Run / Live Progress
Streamed stage tracker (Planning → Researching → Verifying → Reasoning → Reviewing → Writing) with per-source chips going live/failed; running cost counter; cancelable. Never fakes progress.

### Evidence Explorer
Table + detail: each evidence row shows statement, source (tier badge), confidence, freshness, license, and a link to the raw snapshot. Filter by source/agent/confidence; group conflicts visibly. "Supports/Contradicts" relationships to claims.

### Reasoning View
Claim → evidence graph. Expandable claims showing supporting *and* contradicting evidence and their weight toward the verdict. Conflicts flagged.

### Report
Rendered report with sections, inline citations (click → evidence), overall + per-section confidence, data-as-of, disclaimer. Actions: export PDF/MD, share link (revocable), regenerate.

### Maps View
Geospatial context: subject location, POIs, risk overlays (flood, zoning), satellite layer. Deep-link from evidence to map features.

### Timeline / History
All runs for a decision with diffs (verdict/confidence/evidence changes over time). Reproducible: open any past run's pinned snapshot.

### Team / Collaboration
Members & roles, comments/mentions on decisions and claims, activity feed, share settings.

### Settings
Profile, security (MFA, sessions), org, API keys, notifications, appearance (theme).

### Billing
Current plan, usage meters (decision runs, credits), invoices, upgrade/downgrade via Stripe portal.

### Admin (internal/enterprise)
Org & user management, usage analytics, feature flags, audit-log viewer, module enablement.

## 8.4 Component System (core)
`VerdictBadge`, `ConfidenceMeter`, `SourceTierBadge`, `EvidenceRow`, `ClaimCard`, `StageTracker`, `CostCounter`, `CitationLink`, `EmptyState`, `DataTable`, `MapCanvas`, `CommentThread`, `UsageMeter`. All documented in Storybook.

## 8.5 Dark Mode
System-preference default with manual toggle persisted per user. Implemented via `data-theme` on root + CSS variables; all components theme-agnostic. WCAG contrast verified in both themes.

## 8.6 Mobile / Responsive
Responsive-first (PWA). Breakpoints: `sm/md/lg/xl`. Collapsible nav, stacked tabs, bottom action bar on mobile. Data tables become card lists < md. Native apps out of scope for v1 (see PRD §2.10).

## 8.7 Accessibility (WCAG 2.2 AA)
- Semantic HTML + Radix primitives (focus management, ARIA baked in).
- Full keyboard nav; visible focus rings; skip links.
- Color never the sole signal (verdicts pair color + icon + label).
- Live-region announcements for run progress (SSE).
- `prefers-reduced-motion` respected; captions/alt text for media.
- Automated axe checks in CI + manual audits.

## 8.8 Performance
- RSC + streaming; route-level code splitting; image optimization.
- TanStack Query caching + prefetch; skeletons over spinners.
- Targets: LCP < 2.5s, INP < 200ms, CLS < 0.1.

## 8.9 Error & Empty States
Every async surface has explicit loading, empty, partial, and error states with honest copy and a recovery action — mirrors PRD failure states (§2.8). Runs that partially failed show *what* was missing and its impact on confidence.
