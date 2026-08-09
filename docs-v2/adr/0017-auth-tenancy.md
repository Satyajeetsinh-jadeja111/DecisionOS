# ADR-0017 — Authentication & Tenancy Implementation Decisions (M0.2)

- **Status:** Accepted · **Date:** 2026-08-08 · **Complements:** [ADR-0015](0015-row-level-security.md) (RLS), [ADR-0013](0013-redis.md), [ADR-0014](0014-orchestration.md)

## Context
M0.2 implements auth + multi-tenancy on the frozen V2 baseline. Several decisions were left open by the blueprint ([05](../05-data-model.md), [08](../08-safety-and-security.md), [11](../11-api-spec.md), [15](../15-folder-structure.md)); this ADR records how they were resolved so no architecture changed silently ([blueprint-freeze §8](../blueprint-freeze.md)). The approved options are O-1…O-10 from the M0.2 plan.

## Decisions
1. **Service layer package (O-1).** Add `app/services/` (auth, oauth, org, rbac). [16 §16.2](../16-coding-standards.md) mandates *router → service → repository* but [15 §15.2](../15-folder-structure.md) did not name a services package; this fills that gap. Boundaries are import-linter-enforced: `api → services → store`; services never import the HTTP layer or SQLAlchemy directly.
2. **OAuth callback endpoint (O-2).** Add `GET /v1/auth/oauth/{provider}/callback` (the blueprint listed only the initiate route). State + nonce + PKCE are held in Redis between redirect and callback; the id_token is validated (issuer/audience/signature/nonce).
3. **Signup auto-creates a personal org (O-3).** No standalone org-creation endpoint in M0.2; signup creates the user + a personal `organization` + an `owner` `membership`.
4. **Refresh token transport (O-4).** Opaque refresh token in an **HttpOnly + Secure + SameSite** cookie; only its SHA-256 hash is stored. Cookie-authenticated state-changing routes (`/auth/refresh`, `/auth/logout`) require a **double-submit CSRF** token.
5. **Active org in the access token (O-5).** The JWT carries `org` + `role`; tenant context is derived from these **verified** claims — never from a client header. Membership/role is re-checked server-side.
6. **Two DB roles (O-6).** An **owner/migration role** (runs Alembic, may bypass RLS) and a **non-privileged runtime role** (`NOBYPASSRLS`, DML-only grants). The api/worker connect **only** as the runtime role. The runtime role is created inside migration 0001; its password comes from settings/secret store, not the migration file.
7. **RLS scoping + GUCs (O-7).** Org-owned tables (`organization`, `membership`, `invitation`, `idempotency_key`, `audit_log`) enforce org-RLS via a transaction-local `app.current_org` GUC. User-scoped auth tables (`user`, `auth_session`, `auth_identity`) are **not** under org-RLS and are filtered by user id in queries. Two extra GUCs avoid weakening RLS: `app.current_user` (lets a user read their own `membership` rows during the pre-org bootstrap) and `app.invite_token` (lets an invited user read exactly the one invitation whose token they present). All GUCs are transaction-local (`set_config(..., true)`) so no context leaks across pooled connections.
8. **`idempotency_key.run_id` (O-8).** Nullable UUID **without** an FK; the FK to `report_run` is added in M1.1. The table's consuming logic is also M1.2.
9. **Reuse detection algorithm.** Each `/auth/refresh` rotates: the presented session is marked revoked and a new session (`rotated_from` = old) is issued. Presenting a **revoked** (already-rotated) token revokes the **entire family** (a recursive walk over `rotated_from`) and rejects the request. Family revocation is committed in its own transaction before the 401 is raised.
10. **OIDC via Authlib (O-10).** A generic `OIDCProvider` interface; Google is the first adapter. No Google-specific/AI SDK; the Gemini decision (ADR-0016) is untouched.

## Alternatives
- Put service logic in routers or `store` — rejected (violates the layering standard).
- Weaken/disable RLS on `membership`/`invitation` for the bootstrap — rejected (would make isolation app-side; the GUC approach keeps it DB-enforced).
- Refresh token in the response body — rejected (XSS-readable); HttpOnly cookie + CSRF is safer.
- Nuclear "revoke all user sessions" on reuse — rejected in favor of family-scoped revocation.

## Consequences
- ✅ Tenant isolation is enforced by PostgreSQL, provable by a negative cross-tenant test across API/store/worker.
- ✅ Auth follows least privilege (non-privileged runtime role; hashed refresh tokens; short-lived JWT).
- ⚠️ Multi-org "active org" persistence across refresh re-derives the default org (M0.2 has no org-switch UI); a stored active-org is a later refinement.
- ⚠️ Two DB roles add setup steps (handled in migration 0001 + CI/compose config).

## Future Migration
Enterprise fine-grained RBAC (OPA), MFA, SSO/SAML, per-tenant KMS, and schema-per-tenant isolation all attach at these same auth/RLS seams without redesign ([17](../17-migration-path.md)).
