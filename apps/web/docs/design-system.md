# DecisionOS — Design System ("Obsidian & Champagne")

A warm, premium, **non-blue** identity: **obsidian + champagne gold + jade**. Trust,
precision, depth, calm — modern, not dated. Its own identity, not a clone.

## Tokens
Colors are CSS variables (RGB triplets, so Tailwind `<alpha-value>` works) on `:root`
(dark) and `:root[data-theme="light"]` in `app/globals.css`, surfaced through Tailwind
as `bg`, `bg-2`, `surface`, `elevated`, `border`, `text`, `muted`, `faint`, `gold`,
`gold-soft`, `blue`, `cyan`, `success`, `warning`, `danger`.

| Role | Dark | Light |
|---|---|---|
| Background / recessed | `#09090B` obsidian · `#100F12` | `#F4F1E9` ivory · `#FAF8F2` |
| Surface / Elevated | `#171519` / `#201D22` | `#FFFEFB` / `#FAF8F2` |
| Text / Muted / Faint | `#F7F5F1` / `#AAA399` / `#787269` | `#1C1712` / `#5C544A` / `#847B70` |
| **Gold** (decision, primary) | `#E8C580` champagne | `#A68034` |
| **Jade** (`--blue`, interactive/info) | `#54C2B0` | `#148A78` |
| **Mint** (`--cyan`, live/real-time) | `#70D8C2` | `#109480` |
| Success · Warning · Danger | `#5EC696` · `#E4AA60` · `#E26E6E` | `#1E8E60` · `#A87228` · `#C44444` |

**Meaning:** gold = decision / primary / high confidence (sparingly); jade =
interactive & information (the non-blue accent); mint = live/real-time; green =
validated; amber = caution; garnet = risk. Note: the `--blue`/`--cyan` **token names**
are kept for stability but now hold **jade/mint** values — there is no blue in the
theme. Backgrounds layer soft gold + jade radial glows over obsidian for depth.

Radii: `6 / 10 / 14 / 18px`. Spacing follows a 4px scale. Default theme: **dark**
(toggle persists to `localStorage`, applied pre-paint to avoid a flash).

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
A **real animated WebGL** core via **react-three-fiber + drei**: a champagne
crystalline icosahedron with a living distort material, emissive jade/gold nodes
orbiting on tilted rings, and sparkles. `status` (`idle | running | success | warning
| error`) drives color + speed. It is **code-split** (three.js loads only where a core
renders), **SSR-safe** (client-only), and **falls back to the SVG/CSS core**
(`decision-core-svg.tsx`) under `prefers-reduced-motion` or when WebGL is
unavailable — same `DecisionCore` props everywhere.

## Accessibility
Semantic HTML, labelled fields, visible `:focus-visible` outline, keyboard-operable
menus/tabs/command palette, ARIA roles on tablist/menus, sufficient contrast in both
modes, and reduced-motion support.
