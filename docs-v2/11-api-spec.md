# 11 — API Specification (V2 Lean)

## 11.1 Conventions
- **Base:** `/v1`; JSON; `snake_case`; ISO-8601 UTC.
- **Auth:** `Authorization: Bearer <JWT>`; refresh via cookie/rotation ([08](08-safety-and-security.md)).
- **Tenancy:** org derived from token; cross-org → `403`.
- **Async runs:** run creation returns `202` + `run_id` + `stream_url` (SSE). No long-blocking requests.
- **Idempotency:** `Idempotency-Key` on run creation (backed by `idempotency_key` table).
- **Errors:** RFC-9457 `problem+json`.
- **Pagination:** cursor-based.
- **Rate limits:** per user/org; standard `X-RateLimit-*` headers.

*(No public partner API in V2 — that's Beta+. Surface below is for the web app.)*

## 11.2 Resource map (V2)
| Group | Endpoints |
|-------|-----------|
| Auth | `POST /auth/signup` · `/auth/login` · `/auth/refresh` · `/auth/logout` · `GET /auth/oauth/{provider}` · `GET /auth/oauth/{provider}/callback` (added M0.2, ADR-0017) |
| Me/Org | `GET/PATCH /me` · `GET/PATCH /org` · `GET /org/members` · `POST /org/invites` · `POST /invites/{token}/accept` |
| Decisions | `GET/POST /decisions` · `GET/PATCH/DELETE /decisions/{id}` |
| Runs | `POST /decisions/{id}/runs` · `GET /runs/{id}` · `GET /runs/{id}/events` (SSE) · `POST /runs/{id}/cancel` |
| Evidence/Claims | `GET /runs/{id}/evidence` · `GET /runs/{id}/claims` |
| Report | `GET /runs/{id}/report` · `POST /runs/{id}/report/share` · `DELETE /report-shares/{id}` · `GET /r/{share_token}` (public, read-only) · `POST /runs/{id}/report/export` |
| Outcomes | `POST /runs/{id}/outcome` · `GET /runs/{id}/outcome` |
| Billing | `GET /billing` · `POST /billing/checkout` · `POST /billing/portal` · `POST /webhooks/stripe` |
| Admin/Eval | `GET /admin/usage` · `GET /admin/quality` · `GET /admin/review-queue` · `POST /admin/reviews` · `GET /admin/audit` |

## 11.3 SSE run authentication (fixes a V1 gap)
`GET /runs/{id}/events` can't rely on an `Authorization` header from the browser `EventSource`. Instead the client first calls `POST /runs/{id}/stream-token` (authenticated) to get a **short-lived, single-run signed token**, then connects to `/runs/{id}/events?stream_token=…`. The token is opaque, expires in minutes, is scoped to that run, and is **not PII** — satisfying the privacy rule against PII in query strings.

## 11.4 Key flows
```http
POST /v1/decisions/dec_123/runs
Idempotency-Key: 7c9e...
{ "depth": "deep" }

HTTP/1.1 202 Accepted
{ "run_id": "run_456", "status": "queued", "stream_url": "/v1/runs/run_456/events" }
```
```
GET /v1/runs/run_456/events?stream_token=...
event: stage    data: {"stage":"researching","progress":0.4}
event: complete data: {"verdict":"Buy with caution","band":"medium","report_id":"rep_9"}
```
```http
GET /v1/runs/run_456
{
  "run_id":"run_456","status":"complete",
  "verdict":"Buy with caution","confidence_band":"medium",
  "trust_signals":{"completeness":0.8,"corroboration":"mixed","conflicts":1},
  "coverage":{"critical_met":4,"critical_total":5},
  "report_id":"rep_9","cost_usd":0.71
}
```

## 11.5 OpenAPI (excerpt)
```yaml
openapi: 3.1.0
info: { title: DecisionOS API, version: "2.0.0" }
servers: [{ url: /v1 }]
security: [{ bearerAuth: [] }]
components:
  securitySchemes:
    bearerAuth: { type: http, scheme: bearer, bearerFormat: JWT }
  schemas:
    Problem:
      type: object
      properties: { type: {type: string}, title: {type: string}, status: {type: integer}, detail: {type: string} }
    ConfidenceBand:
      type: string
      enum: [high, medium, low, insufficient]
    Verdict:
      type: string
      enum: ["buy", "buy_with_caution", "do_not_buy", "insufficient_evidence"]
    Decision:
      type: object
      required: [id, domain_key, title, status]
      properties:
        id: {type: string}
        domain_key: {type: string, enum: [property]}
        title: {type: string}
        inputs: {type: object}
        status: {type: string, enum: [draft, ready, running, complete, failed]}
    ReportRun:
      type: object
      properties:
        run_id: {type: string}
        status: {type: string, enum: [queued, planning, researching, reasoning, reporting, complete, failed, cancelled]}
        verdict: {$ref: '#/components/schemas/Verdict'}
        confidence_band: {$ref: '#/components/schemas/ConfidenceBand'}
        trust_signals: {type: object}
        coverage: {type: object}
        cost_usd: {type: number}
    Outcome:
      type: object
      properties:
        followed: {type: boolean}
        result: {type: string}
        would_repeat: {type: boolean}
        notes: {type: string}
paths:
  /decisions/{id}/runs:
    post:
      summary: Start a report run (async)
      parameters:
        - {name: id, in: path, required: true, schema: {type: string}}
        - {name: Idempotency-Key, in: header, schema: {type: string}}
      requestBody:
        content: { application/json: { schema: { type: object, properties: { depth: {type: string, enum: [shallow, deep]} } } } }
      responses:
        "202": { description: Accepted, content: { application/json: { schema: { type: object, properties: { run_id: {type: string}, status: {type: string}, stream_url: {type: string} } } } } }
        "402": { description: Quota exceeded, content: { application/json: { schema: { $ref: '#/components/schemas/Problem' } } } }
  /runs/{id}:
    get:
      summary: Get run status/result
      parameters: [{name: id, in: path, required: true, schema: {type: string}}]
      responses:
        "200": { description: OK, content: { application/json: { schema: { $ref: '#/components/schemas/ReportRun' } } } }
  /runs/{id}/outcome:
    post:
      summary: Submit real-world outcome
      parameters: [{name: id, in: path, required: true, schema: {type: string}}]
      requestBody: { content: { application/json: { schema: { $ref: '#/components/schemas/Outcome' } } } }
      responses: { "204": { description: Recorded } }
```

---
### Why / Alternatives / Trade-offs / Migration
- **Why lean surface:** only what the web app needs; fewer endpoints to secure/test.
- **Alternatives:** ship a public API now (V1) — deferred to Beta; premature before PMF.
- **Trade-offs:** partners can't integrate yet.
- **Migration:** the same handlers become the public API by adding API-key auth + scopes + webhooks ([17](17-migration-path.md)).
