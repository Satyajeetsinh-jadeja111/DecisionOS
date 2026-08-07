# 10 — Security

## 10.1 Security Principles
Defense in depth · least privilege · secure by default · zero-trust between services · encrypt everything · audit everything · **treat all external/fetched content as untrusted data, never instructions.**

## 10.2 Authentication
- **JWT access tokens** (short-lived, ~15 min) + **rotating refresh tokens** (httpOnly, secure cookie; refresh-token rotation with reuse detection → revoke family).
- **OAuth2 / OIDC** SSO (Google, Microsoft; SAML for enterprise).
- **MFA** (TOTP; WebAuthn later) — enforced for admins and optionally per-org.
- Password hashing with **Argon2id**; breached-password check on set.
- Session management: device/session list, revoke, forced logout on password change.

## 10.3 Authorization (RBAC)
- Roles: Owner, Admin, Editor, Viewer, Billing (see [PRD §2.6](02-prd.md)).
- **Enforced server-side** at the service layer (never trust the client). Every request resolves `(user, org, role)` → permission check.
- **Tenant isolation** via Postgres **RLS** + explicit `org_id` scoping in queries; cross-tenant access is impossible by construction.
- API keys carry **scopes**; principle of least privilege for programmatic access.
- Future: attribute/row-level policy engine (OPA) for enterprise fine-grained rules.

## 10.4 Encryption
| State | Mechanism |
|-------|-----------|
| In transit | TLS 1.2+ everywhere (edge + internal mTLS at scale) |
| At rest | KMS-managed encryption for RDS, S3, EBS, backups |
| Field-level | Envelope encryption for the most sensitive fields (e.g. PII) |
| Secrets | AWS Secrets Manager / KMS; never in code, images, or logs |

## 10.5 Rate Limiting & Abuse Prevention
- Token-bucket limits per IP, user, org, and API key (Redis).
- Progressive backoff + `Retry-After`; CAPTCHA on suspicious auth flows (the *platform* presents it — the agent never solves CAPTCHAs).
- Quota enforcement per plan; anomaly detection on usage spikes.

## 10.6 Audit Logging
- Append-only `audit_log` for all sensitive actions (auth, role changes, exports, billing, admin, data deletion) with actor, IP, before/after, timestamp.
- Immutable retention; exportable for enterprise compliance; tamper-evident (hash chaining optional).

## 10.7 Prompt Injection & AI-Specific Defense
The biggest novel risk: fetched web/document content trying to hijack agents.

| Threat | Defense |
|--------|---------|
| Injected instructions in fetched content | Content is wrapped as *data*; system prompts state fetched text is never authoritative; instruction/data separation enforced by the gateway |
| Data exfiltration via tool calls | Egress allow-list; agents can only call registered connectors; no arbitrary URLs from model output without validation |
| Prompt leaking / system-prompt theft | Minimal secrets in prompts; secrets never in prompts; output filtering |
| Malicious tool arguments | Strict schema validation of all tool/model outputs before execution |
| Over-broad autonomy | Agents are advisory; no irreversible actions; **never executes financial transactions**; high-impact verdicts gated by human review |
| Poisoned/low-quality sources | Source tiering + fact-checking + corroboration; suspicious sources down-weighted |
| PII to third-party LLMs | Minimize/redact PII before external calls; prefer local models for sensitive extraction; DPA with providers |
| Cost/DoS via runaway loops | Per-run token/time/$ budgets; bounded re-plan loops; circuit breakers |

All model/tool traffic flows through the **LLM/Tool Gateway**, the single enforcement point for sanitization, allow-lists, budgets, and audit.

## 10.8 Data Privacy & Compliance
- **GDPR/CCPA-ready:** data export & deletion ("right to be forgotten") jobs that purge DB rows + S3 artifacts + derived embeddings, audited.
- **Data minimization:** collect only what a decision needs; configurable retention per org.
- **Tenant data isolation** end-to-end; no cross-tenant training or memory leakage.
- **DPAs** with subprocessors (LLM/data vendors); data residency options for enterprise.
- **PII handling:** classified, encrypted, access-logged; excluded from third-party prompts where feasible.
- Clear **disclaimers:** DecisionOS provides decision support, not licensed legal/financial advice.

## 10.9 Application Security (SDLC)
- Dependency scanning (`pip-audit`, `npm audit`), container scanning (Trivy), SAST, secret scanning (gitleaks) in CI; SBOM per build.
- Input validation everywhere (Pydantic / Zod); output encoding; parameterized queries (no raw SQL string building).
- CSRF protection on cookie auth; strict CORS; security headers (CSP, HSTS, X-Frame-Options).
- Regular pen-tests; responsible-disclosure / bug-bounty program.

## 10.10 Threat Model (STRIDE summary)
| Category | Example | Mitigation |
|----------|---------|-----------|
| Spoofing | Stolen token | Short TTL, rotation, reuse detection, MFA |
| Tampering | Modified evidence | Immutable evidence, audit, integrity checks |
| Repudiation | "I didn't export that" | Audit log with actor+IP |
| Information disclosure | Cross-tenant leak | RLS, scoping, encryption |
| Denial of service | Runaway runs | Budgets, rate limits, autoscaling, circuit breakers |
| Elevation of privilege | Viewer starts run | Server-side RBAC, scoped API keys |

## 10.11 Incident Response
Documented runbook: detect (alerts) → triage/severity → contain → eradicate → recover → postmortem. On-call rotation; breach-notification process aligned to legal obligations; regular tabletop exercises.
