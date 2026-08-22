# DecisionOS — API Integration

The web app talks only to the DecisionOS FastAPI backend (`NEXT_PUBLIC_API_URL`,
default `http://localhost:8001/v1`). All access goes through `lib/api` — no scattered
`fetch()`.

## Client (`lib/api/client.ts`)
- Base URL + JSON handling; `Bearer` access token from `lib/api/token.ts`.
- `credentials: "include"` so the HttpOnly refresh + CSRF cookies flow.
- **Error normalization** → `ApiError { status, problem, retryAfter }` with helpers
  (`isAuth/isForbidden/isNotFound/isRateLimited`, `fieldMessage`). RFC-9457
  `problem+json` is parsed; internals are never surfaced.
- **401 → single-flight refresh → retry** via `POST /auth/refresh` (CSRF header from
  the readable `decisionos_csrf` cookie); on failure the token is cleared.
- `AbortSignal` support for cancellation.

## Resource map (actual backend contracts)

| Group | Endpoint | Module |
|---|---|---|
| Auth | `POST /auth/signup` · `/auth/login` · `/auth/refresh` · `/auth/logout` | `auth.ts` |
| Account | `GET /me` · `GET /org/members` | `resources.ts` (`org`) |
| Decisions | `GET/POST /decisions` · `GET/PATCH/DELETE /decisions/{id}` | `decisions` |
| Runs | `POST /decisions/{id}/runs` (202, `Idempotency-Key`) · **`GET /decisions/{id}/runs`** · `GET /runs/{id}` · `POST /runs/{id}/cancel` · `POST /runs/{id}/stream-token` | `runs` |
| Evidence / Claims | `GET /runs/{id}/evidence` · `GET /runs/{id}/claims` | `evidence`, `claims` |
| Report | `GET /runs/{id}/report` · `POST /runs/{id}/report/share` · `DELETE /report-shares/{id}` · public `GET /r/{token}` | `reports` |
| Outcome | `GET/POST /runs/{id}/outcome` | `outcomes` |
| SSE | `GET /runs/{id}/events?stream_token=…` | `events.ts` |

### Added for the UI
**`GET /decisions/{id}/runs`** (list runs for a decision, newest first) was added to
the backend — the service method existed but wasn't exposed. It is read-only,
RLS-scoped, and let the workspace load a decision's latest run on reload. A regression
test lives in `tests/integration/test_pipeline_e2e.py::test_list_runs_for_decision`.

### Missing backend capabilities (not faked)
Surfaced as "soon" / graceful empty states rather than fabricated data:
- No **global** aggregate lists (all evidence / all reports / all runs / sources /
  activity across decisions) — evidence/claims/reports are per-run.
- Member **management** (invite/role change) exists in the API but has no management
  UI yet; the members list is shown read-only.
- Confidence **bands** are a later backend milestone; the UI shows deterministic
  coverage + trust signals and states that bands are not yet scored.

## Security
- Provider keys never reach the browser; `NEXT_PUBLIC_*` carries only the API URL.
- Role/tenant come from `/me`; the UI reflects RBAC (e.g. viewers can't run analyses)
  but the **backend enforces** it — the UI is never the authority.
- No second auth system; the app reuses the backend's JWT + refresh-cookie + CSRF.
