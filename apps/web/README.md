# DecisionOS — Web

The production frontend for DecisionOS: a decision-intelligence SaaS for high-stakes
decisions (first vertical: **Property Intelligence**). It is an independent
presentation layer over the existing FastAPI backend — it never bypasses auth, RLS,
RBAC, or the API contracts, and it never fabricates data.

Built with **Next.js 14 (App Router)**, **TypeScript (strict)**, and **Tailwind CSS**.
Deliberately **zero extra runtime dependencies** (icons are inline SVG, motion is
CSS, the 3D "Decision Core" is SVG/CSS) so the build stays fast and reliable and
works offline.

## Setup

```bash
cd apps/web
npm install
cp .env.local.example .env.local     # set NEXT_PUBLIC_API_URL
npm run dev                          # http://localhost:3000
```

The backend must be running and reachable at `NEXT_PUBLIC_API_URL` with CORS
allowing `http://localhost:3000` (it does by default). See the repo root README for
starting the API (`http://localhost:8001` locally).

### Environment

| Variable | Purpose |
|---|---|
| `NEXT_PUBLIC_API_URL` | Base URL of the DecisionOS API, incl. `/v1` (e.g. `http://localhost:8001/v1`). **Public** — never put secrets in `NEXT_PUBLIC_*`. |

Provider API keys (Gemini/OpenAI) **never** reach the browser — they live only in the
backend. The web app talks solely to the DecisionOS API.

## Scripts

```bash
npm run dev         # dev server
npm run build       # production build
npm run typecheck   # tsc --noEmit (strict)
npm run lint        # next lint
```

## Architecture

```
app/                     # App Router routes
  page.tsx               # marketing landing (/)
  login, signup          # auth
  app/                   # authenticated shell (AuthGuard + AppShell)
    page.tsx             # dashboard
    decisions/           # list · new (wizard) · [id] workspace
    settings/
  r/[token]/             # public, read-only shared report
components/
  ui/                    # design-system primitives (button, input, card, badge, …)
  layout/                # app shell, sidebar, topbar, command palette, auth guard
  decision/ evidence/ claim/ run/ report/   # domain components
  visualizations/        # DecisionCore (SVG/CSS)
lib/
  api/                   # typed API client + resource modules + SSE
  auth-context.tsx       # AuthProvider / useAuth (backend is the authority)
  hooks.ts               # useQuery / useMutation (dependency-free server state)
  format.ts, cn.ts
```

### Authentication
JWT **access token** (returned in the login/signup body) is sent as a `Bearer`
header; the **refresh token** is an HttpOnly cookie the browser sends automatically,
paired with a CSRF double-submit token. On a `401` the client performs a single
silent refresh and retries. Role/tenant come from `/me` — never trusted from the
token or `localStorage`. The backend remains the authority for every action; the UI
only *reflects* permissions (e.g. viewers see run controls disabled).

### State
`useQuery` / `useMutation` (small, dependency-free) manage server state with
loading / error / empty / success states, cancellation, and polling (used to track a
run to completion). Client-only UI state (sidebar, theme, command palette) is local.

### Live progress (SSE)
The workspace streams run events over `EventSource`, authorized by a short-lived,
single-run stream token minted from `POST /runs/{id}/stream-token` (no PII in the
URL). It auto-reconnects and closes on a terminal event.

## Design & motion
See [`docs/design-system.md`](docs/design-system.md). Dark "intelligence" mode is
default; a light "professional" mode is designed intentionally. All motion honors
`prefers-reduced-motion`.

## Backend contract
See [`docs/api-integration.md`](docs/api-integration.md) for the full endpoint map,
including the one endpoint added for the UI (`GET /decisions/{id}/runs`) and the
capabilities intentionally deferred to later backend milestones.

## Known limitations
- **Global** Evidence/Reports/Sources/Activity lists and member management have no
  backing API yet (evidence/claims/reports are per-run); those nav entries are shown
  as "soon" rather than faked. Confidence **bands** are a later backend milestone —
  the UI shows deterministic coverage + trust signals and says so.
- No automated component/E2E test suite yet (Vitest/Playwright) — the app is verified
  by a real browser walkthrough against the live API; adding those is the next step.
