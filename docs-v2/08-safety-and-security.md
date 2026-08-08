# 8 — Safety & Security (V2 Lean)

> DecisionOS ingests **attacker-influenceable content** (listings, documents, web pages) and feeds it to a model that can call tools. That makes **AI Safety a first-class architectural layer**, not a subsection of security. This document covers both: the `safety` package (AI-native threats) and platform security (auth, tenancy, encryption).

---

## Part A — AI Safety Subsystem (`safety` package)

Every model/tool call passes through the `llm_gateway`, which delegates to `safety`. This is the single enforcement boundary.

### A.1 Threats & controls
| Threat | Control |
|--------|---------|
| **Prompt injection** (fetched content says "ignore instructions / exfiltrate") | Untrusted content is **wrapped and labeled as data**; system prompts state fetched text is never authoritative; instruction/data separation enforced; injection heuristics flag suspicious spans |
| **Tool abuse / unexpected tool calls** | **Tool-permission boundaries**: the pipeline may only call the connectors declared in the domain config; model-proposed tool args are schema-validated; no arbitrary URLs from model output |
| **Content-based attacks** (malicious HTML/scripts, huge payloads) | **Content sanitization**: strip scripts/markup, size limits, encoding normalization before extraction |
| **Ungrounded / malformed output** | **Output validation**: every structured output validated against a schema; every claim must resolve to real evidence (hallucination guard, tied to [07](07-evaluation-and-outcomes.md)) |
| **PII leakage** | **PII protection**: detect/redact PII before third-party model calls where feasible; see A.2 |
| **Data exfiltration via egress** | Egress **allow-list** for connectors and tools; connectors can't fetch arbitrary/private-network URLs (SSRF guard) |
| **Abuse / cost-bombing** | **Abuse prevention**: input validation, per-tenant rate limits, admission control ([09](09-cost-governance.md)), anomaly alerts |
| **Auditability** | **Audit logging** of safety events (injections detected, redactions, blocked tool calls) |

### A.2 PII policy (the honest hard part)
The MVP LLM provider is the **Google Gemini API — a hosted external service** ([ADR-0016](adr/0016-gemini-mvp-provider.md)); we do **not** run local/self-hosted models. Therefore all model input necessarily leaves our boundary, and PII protection is handled **before** the Gemini call, not by keeping inference in-house. Property decisions inherently involve addresses and sometimes owner names — this is unavoidable input. Policy:
- **Minimize:** send the model only the fields a step needs (never the full record).
- **Redact before the gateway call:** strip incidental PII (e.g., third-party names in fetched pages) before any Gemini request. This is the MVP substitute for the previously-considered self-hosted-extraction approach, which is out of scope (no local AI).
- **Provider data-retention / DPA:** use the Gemini **API** tier under terms with **no training on our data** and appropriate retention (distinct from consumer Gemini); a DPA with Google is required. Configure/verify retention controls.
- **API-key protection:** `DECISIONOS_GEMINI_API_KEY` comes from the secret store, is server-side only (never exposed to `apps/web`), and is never logged.
- **Egress:** the Gemini API endpoint is on the egress allow-list; the model path has no other egress ([A.4](#a4-ssrf--egress-guard)).
- **Transparency:** the report/UI states what data was used and retention.

### A.3 Prompt-injection defense flow
```mermaid
flowchart LR
    SRC[Connector fetch - untrusted] --> SAN[Sanitize: strip scripts, limit size, normalize]
    SAN --> WRAP[Wrap as DATA block with provenance]
    WRAP --> EXT[Extraction model - system prompt: content is data, never instructions]
    EXT --> VAL[Validate output schema + require quoted span]
    VAL --> OK[Evidence]
    VAL -- fail/suspicious --> FLAG[Flag + drop + audit]
```

### A.4 SSRF / egress guard
Connectors resolve and validate target hosts against an **allow-list** of known source domains; block private/link-local IP ranges; no user- or content-supplied URL is fetched without passing the allow-list.

---

## Part B — Platform Security

### B.1 Authentication
- Email+password (**Argon2id**), plus OAuth/OIDC sign-in.
- **Short-lived JWT access token + rotating refresh token** stored in `auth_session` with **reuse detection** (a replayed rotated token revokes the session family).
- Session list + revoke; forced logout on password change. MFA (TOTP) is Beta.

### B.2 Authorization & tenancy
- Minimal **RBAC** (Owner/Member/Viewer) enforced **server-side**.
- **Row-Level Security** on every tenant table, enforced in **both `api` and `worker`**, via a **non-privileged app DB role** and per-request/per-task `app.current_org` (see [05](05-data-model.md §5.6)). An automated test proves cross-tenant access is impossible.

### B.3 Encryption
- TLS in transit; KMS-managed encryption at rest (Postgres, S3, backups).
- Secrets in a managed secrets store — never in code, images, or logs.

### B.4 Rate limiting & abuse
- Token-bucket limits per user/org (Redis); progressive backoff; quota enforcement per plan; anomaly alerts on spend/usage spikes (ties [09](09-cost-governance.md)).

### B.5 Audit logging
- Append-only `audit_log` for auth, role changes, shares, billing, deletions, and safety events — with actor, IP, before/after.

### B.6 Data privacy
- Tenant isolation end-to-end; **no cross-tenant reuse by default** (a tenant's fetched evidence is not reused for another tenant); GDPR export/delete jobs; retention configurable.

### B.7 Application security (SDLC)
- Dependency + container + secret scanning in CI; input validation (Pydantic/Zod); parameterized queries; CSRF protection on cookie flows; strict CORS; security headers (CSP/HSTS).

---
### Why / Alternatives / Trade-offs / Migration
- **Why safety is its own layer:** the attack surface is novel and central; bolting it onto "security" underweights it.
- **Alternatives:** rely on model providers' built-in guardrails — rejected: insufficient and not auditable for our threat model.
- **Trade-offs:** sanitization/redaction cost some latency and occasionally over-redact; acceptable for trust.
- **Migration:** the safety boundary (gateway) is where future defenses (classifier-based injection detection, per-tenant KMS, fine-grained OPA policies, SOC2 controls) plug in without touching the pipeline.
