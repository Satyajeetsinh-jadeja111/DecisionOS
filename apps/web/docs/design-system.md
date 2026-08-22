# DecisionOS — Design System

A "Classic Intelligence + Modern SaaS" language: trust, precision, depth, calm. It is
its own identity — not a clone of any product.

## Tokens
Colors are CSS variables (RGB triplets, so Tailwind `<alpha-value>` works) defined on
`:root` (dark) and `:root[data-theme="light"]` in `app/globals.css`, surfaced through
Tailwind as `bg`, `surface`, `elevated`, `border`, `text`, `muted`, `faint`, `gold`,
`blue`, `cyan`, `success`, `warning`, `danger`.

| Role | Dark | Light |
|---|---|---|
| Background | `#07111F` midnight | `#F7F5F0` warm white |
| Surface / Elevated | `#101D31` / `#14233A` | `#FFFFFF` / `#FCFBF8` |
| Text / Muted | `#F5F7FA` / `#A9B4C5` | `#111827` / `#475569` |
| Gold (decision, primary) | `#D6B36A` | `#B0893C` |
| Blue (intelligence) · Cyan (live) | `#6EA8FE` · `#59C7D9` | `#2B6CD6` · `#2096A8` |
| Success · Warning · Danger | `#56B88A` · `#E3A85C` · `#D96B6B` | tuned per mode |

**Meaning:** gold = decision / primary / high confidence (used sparingly); blue =
information / interactive; cyan = live/real-time; green = validated; red = risk.

Radii: `6 / 10 / 14 / 18px`. Spacing follows a 4px scale. Default theme: **dark**
(toggle persists to `localStorage` and is applied pre-paint to avoid a flash).

## Typography
- **Inter** — UI (400–700)
- **Instrument Serif** — editorial headings, report titles, decision statements only
- **JetBrains Mono** — numbers/metrics (tabular), code, keyboard hints

Loaded via Google Fonts `<link>` with full local fallback stacks, so the app renders
cleanly even if the font CDN is unreachable.

## Components (`components/ui`)
`Button` (primary/secondary/ghost/danger/subtle · sm/md/lg · loading/icon),
`Input` / `Textarea` / `Field`, `Card` / `SectionTitle`, `Badge` / `SourceBadge`,
`RunStatusBadge` / `DecisionStatusBadge`, `Tabs`, `ConfidenceRing`, `MetricCard`,
`Skeleton` / `Spinner` / `EmptyState` / `ErrorState` / `InlineAlert`. Domain
components live under `components/{decision,evidence,claim,run,report,visualizations}`.
Every data view has loading / empty / error / success states.

## Motion
Durations: 150ms micro · 220ms standard · 350ms panel · 500–800ms hero. Effects are
restrained: opacity fades, small `translateY`, `scale(0.98→1)`, ring/orbit pulses,
progress transitions. **All motion is disabled under `prefers-reduced-motion`**
(global CSS rule + the Decision Core drops rotation/parallax).

## Decision Core (`components/visualizations/decision-core.tsx`)
A crystalline intelligence core with thin gold/blue orbiting evidence nodes — pure
SVG + CSS (no WebGL dependency, renders everywhere, degrades gracefully). Props:
`status` (`idle | running | success | warning | error`) and `size`. Idle breathes,
running speeds the orbits and pulses nodes, success/error recolor. Mouse parallax
only when motion is allowed. A future three.js version can swap in behind the same
props.

## Accessibility
Semantic HTML, labelled fields, visible `:focus-visible` outline, keyboard-operable
menus/tabs/command palette, ARIA roles on tablist/menus, sufficient contrast in both
modes, and reduced-motion support.
