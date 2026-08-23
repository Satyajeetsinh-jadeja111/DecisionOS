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
| Background / deep | `#080807` obsidian · `#0B0A09` | `#F3EFE6` ivory · `#F8F4EA` |
| Surface / Elevated / Raised | `#12110F` / `#191713` / `#211E18` | `#FFFDF8` / `#F8F4EA` / `#FFFDF8` |
| Text / Secondary / Muted | `#F5F1E8` / `#B7B0A3` / `#817A70` | `#1D1813` / `#756D62` / `#847B76` |
| **Champagne** (`--gold`, primary) | `#E8C580` (highlight `#F4DCA8`, shadow `#A6813E`) | `#A68034` |
| **Jade** (`--blue`, interactive/info) | `#55C5B2` | `#168878` |
| **Mint** (`--cyan`, live/real-time) | `#7ADAC7` | `#168878` |
| Success · Warning · Danger | `#62C99A` · `#E4AD62` · `#D96B6B` | `#378D62` · `#B97827` · `#B44E4E` |
| Borders | champagne-tinted @ 12% / 24% | ink-tinted @ 12% |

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

## Decision Intelligence Core (`components/visualizations/decision-core.tsx`)
A **real animated WebGL** object via **react-three-fiber + drei**: a multi-layer
crystal — a luminous faceted inner icosahedron, a translucent obsidian-glass shell,
and a champagne wire lattice — with an **internal jade light source**, evidence nodes
(with soft haloes) orbiting on thin arcs, and floating dust (Sparkles). `status`
(`idle | running | success | warning | error`) recolors and re-paces it (running
speeds the orbits + brightens; failed desaturates to a restrained garnet). Subtle,
lerped **pointer parallax**; **lower geometry** at small sizes. It is **code-split**
(three.js loads only where a core renders), **SSR-safe** (client-only), and **falls
back to the SVG/CSS core** (`decision-core-svg.tsx`) under `prefers-reduced-motion` or
without WebGL — same `DecisionCore` props everywhere.

## Motion
Scroll reveals via **Framer Motion** (`components/motion/reveal.tsx`: `Reveal`,
`RevealLines`) with editorial easing `cubic-bezier(.22,1,.36,1)` and timings
120–1400ms. Reduced-motion renders everything statically. The atmospheric background
(faint champagne architectural grid + film grain + soft radial light) is CSS-only at
very low opacity — depth without noise.

## Accessibility
Semantic HTML, labelled fields, visible `:focus-visible` outline, keyboard-operable
menus/tabs/command palette, ARIA roles on tablist/menus, sufficient contrast in both
modes, and reduced-motion support.
