# `apps/web` — DecisionOS frontend

Next.js (App Router) + React + TypeScript + Tailwind (ADR-0003,
[12-frontend](../../docs-v2/12-frontend.md)).

**M0.1 scope:** a blank **unauthenticated** application shell only. Auth, the
dashboard, and the report/evidence UI arrive in later milestones. Radix primitives
and the component library are added when the first real components land (to avoid
unnecessary dependencies now).

## Develop
```bash
cp .env.example .env.local
npm install
npm run dev        # http://localhost:3000
npm run lint
npm run typecheck  # tsc --noEmit
npm run build
```

**Boundary:** the web app talks to the API over HTTP only; it never imports Python
packages (§15.5).

> Note: this package was authored during M0.1 but **not** built/installed in the
> implementation environment (no Node package manager was available there). It is
> verified by the `frontend` CI job (`npm ci` → lint → typecheck → build).
