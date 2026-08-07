# 7 — API Specification

## 7.1 Conventions
- **Base:** `https://api.decisionos.com/v1`
- **Format:** JSON; `snake_case` fields; ISO-8601 UTC timestamps.
- **Auth:** `Authorization: Bearer <JWT>` (user) or `X-API-Key` (programmatic).
- **Tenancy:** org derived from token; cross-org access → `403`.
- **Idempotency:** mutating POSTs accept `Idempotency-Key`.
- **Pagination:** cursor-based (`?limit=&cursor=`), returns `next_cursor`.
- **Errors:** RFC-9457 problem+json: `{ "type","title","status","detail","errors":[] }`.
- **Long operations:** decision runs are async → `202` + `run_id` + SSE stream URL.
- **Versioning:** URL-versioned (`/v1`); additive changes non-breaking.

## 7.2 Rate Limits
Per user, per org, and per API key (token bucket in Redis). Headers: `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `Retry-After`.

## 7.3 Resource Map

| Group | Endpoints |
|-------|-----------|
| Auth | `POST /auth/signup`, `/auth/login`, `/auth/refresh`, `/auth/logout`, `/auth/mfa`, `GET /auth/oauth/{provider}` |
| Users | `GET/PATCH /me`, `GET /users/{id}` (admin) |
| Orgs | `POST /orgs`, `GET/PATCH /orgs/{id}`, `GET /orgs/{id}/members`, `POST /orgs/{id}/invites`, `PATCH /orgs/{id}/members/{uid}` |
| Projects | `GET/POST /projects`, `GET/PATCH/DELETE /projects/{id}` |
| Modules | `GET /modules`, `GET /modules/{key}` (intake schema) |
| Decisions | `GET/POST /decisions`, `GET/PATCH/DELETE /decisions/{id}` |
| Runs | `POST /decisions/{id}/runs`, `GET /runs/{id}`, `GET /runs/{id}/events` (SSE), `POST /runs/{id}/cancel` |
| Evidence | `GET /runs/{id}/evidence`, `GET /evidence/{id}` |
| Claims | `GET /runs/{id}/claims` |
| Reports | `GET /runs/{id}/report`, `POST /runs/{id}/report/export`, `POST /reports/{id}/share`, `DELETE /reports/{id}/share` |
| Simulation | `POST /runs/{id}/simulate`, `GET /runs/{id}/simulations` |
| Billing | `GET /billing/subscription`, `POST /billing/checkout`, `POST /billing/portal`, `POST /webhooks/stripe` |
| API keys | `GET/POST /api-keys`, `DELETE /api-keys/{id}` |
| Admin | `GET /admin/usage`, `GET /admin/audit`, `GET/PATCH /admin/flags`, `GET /admin/orgs` |

## 7.4 Key Flows

### Start a decision run (async)
```http
POST /v1/decisions/dec_123/runs
Idempotency-Key: 7c9e...
{ "depth": "deep", "notify": true }
```
```http
HTTP/1.1 202 Accepted
{
  "run_id": "run_456",
  "status": "planning",
  "stream_url": "/v1/runs/run_456/events"
}
```

### Stream progress (SSE)
```
GET /v1/runs/run_456/events
event: stage    data: {"stage":"researching","progress":0.4}
event: evidence data: {"evidence_id":"evd_1","source":"Land Registry"}
event: complete data: {"verdict":"Caution","confidence":72,"report_id":"rep_9"}
```

### Read result
```http
GET /v1/runs/run_456
{
  "run_id":"run_456","status":"complete",
  "verdict":"Caution","confidence":72,
  "counts":{"evidence":41,"claims":12,"conflicts":2},
  "report_id":"rep_9","cost_usd":0.83
}
```

## 7.5 OpenAPI (excerpt)

```yaml
openapi: 3.1.0
info:
  title: DecisionOS API
  version: "1.0.0"
servers:
  - url: https://api.decisionos.com/v1
security:
  - bearerAuth: []
  - apiKeyAuth: []
components:
  securitySchemes:
    bearerAuth: { type: http, scheme: bearer, bearerFormat: JWT }
    apiKeyAuth: { type: apiKey, in: header, name: X-API-Key }
  schemas:
    Problem:
      type: object
      properties:
        type: { type: string }
        title: { type: string }
        status: { type: integer }
        detail: { type: string }
        errors:
          type: array
          items: { type: object }
    Decision:
      type: object
      required: [id, module_key, title, status]
      properties:
        id: { type: string }
        project_id: { type: string }
        module_key: { type: string }
        title: { type: string }
        inputs: { type: object }
        status: { type: string, enum: [draft, ready, running, complete, failed] }
        created_at: { type: string, format: date-time }
    DecisionRun:
      type: object
      properties:
        run_id: { type: string }
        decision_id: { type: string }
        status: { type: string, enum: [planning, researching, verifying, reasoning, reviewing, writing, complete, failed, cancelled] }
        verdict: { type: string, nullable: true }
        confidence: { type: integer, minimum: 0, maximum: 100, nullable: true }
        cost_usd: { type: number, nullable: true }
    Evidence:
      type: object
      properties:
        id: { type: string }
        statement: { type: string }
        confidence: { type: number }
        source: { $ref: '#/components/schemas/Source' }
        license: { type: string }
        observed_at: { type: string, format: date-time }
    Source:
      type: object
      properties:
        id: { type: string }
        name: { type: string }
        tier: { type: string }
        reliability: { type: number }
paths:
  /decisions:
    get:
      summary: List decisions
      parameters:
        - { name: limit, in: query, schema: { type: integer, default: 25 } }
        - { name: cursor, in: query, schema: { type: string } }
      responses:
        "200":
          description: OK
          content:
            application/json:
              schema:
                type: object
                properties:
                  data: { type: array, items: { $ref: '#/components/schemas/Decision' } }
                  next_cursor: { type: string, nullable: true }
    post:
      summary: Create decision
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [module_key, title, inputs]
              properties:
                project_id: { type: string }
                module_key: { type: string }
                title: { type: string }
                inputs: { type: object }
      responses:
        "201": { description: Created, content: { application/json: { schema: { $ref: '#/components/schemas/Decision' } } } }
        "422": { description: Validation error, content: { application/json: { schema: { $ref: '#/components/schemas/Problem' } } } }
  /decisions/{id}/runs:
    post:
      summary: Start a decision run (async)
      parameters:
        - { name: id, in: path, required: true, schema: { type: string } }
        - { name: Idempotency-Key, in: header, schema: { type: string } }
      requestBody:
        content:
          application/json:
            schema:
              type: object
              properties:
                depth: { type: string, enum: [shallow, deep] , default: deep }
                notify: { type: boolean, default: true }
      responses:
        "202":
          description: Accepted
          content:
            application/json:
              schema:
                type: object
                properties:
                  run_id: { type: string }
                  status: { type: string }
                  stream_url: { type: string }
        "402": { description: Quota/payment required, content: { application/json: { schema: { $ref: '#/components/schemas/Problem' } } } }
  /runs/{id}:
    get:
      summary: Get run status/result
      parameters: [ { name: id, in: path, required: true, schema: { type: string } } ]
      responses:
        "200": { description: OK, content: { application/json: { schema: { $ref: '#/components/schemas/DecisionRun' } } } }
```

*(The full spec continues for every resource in §7.3 following these patterns; this excerpt establishes the contract and shapes.)*

## 7.6 Status Codes (canonical use)
`200` ok · `201` created · `202` accepted (async run) · `204` no content · `400` malformed · `401` unauthenticated · `402` payment/quota · `403` forbidden (RBAC/tenant) · `404` not found · `409` conflict/idempotency · `422` validation · `429` rate limited · `5xx` server (never returns a fabricated verdict).

## 7.7 Webhooks (outbound)
Partners subscribe to `run.completed`, `run.failed`, `report.exported`. Signed with HMAC; retried with backoff; delivery log retained.
