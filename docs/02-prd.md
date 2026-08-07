# 2 — Product Requirements Document (PRD)

## 2.1 Scope
This PRD covers the **core platform** plus the **Property Intelligence** reference module. Feature IDs are stable references used in the [Development Plan](11-development-plan.md).

## 2.2 Core Concepts (Domain Language)

| Term | Definition |
|------|-----------|
| **Decision** | A user's high-stakes question bound to a domain module (e.g. "Should I buy 12 Oak St?"). |
| **Decision Run** | One execution of the pipeline producing a recommendation + report. Decisions can have many runs (re-runs, what-ifs). |
| **Evidence** | An atomic, sourced fact with metadata (source, timestamp, confidence, license). |
| **Claim** | An assertion in the report, backed by ≥1 evidence item. |
| **Recommendation** | The verdict (e.g. Buy / Caution / Avoid) + confidence + rationale. |
| **Module** | A pluggable decision domain defining schema, agents, scoring, and report template. |
| **Workspace / Project** | Container grouping related decisions, members, and assets. |
| **Simulation** | A "what-if" variant of a decision with altered inputs. |

## 2.3 Feature Catalog

| ID | Feature | Tier | Priority |
|----|---------|------|----------|
| F-01 | Auth & account (signup, login, SSO, MFA) | All | P0 |
| F-02 | Organizations, teams, roles (RBAC) | Team+ | P0 |
| F-03 | Create Decision (guided intake per module) | All | P0 |
| F-04 | Decision Run pipeline (research→reason→report) | All | P0 |
| F-05 | Evidence Explorer (view, filter, trace sources) | All | P0 |
| F-06 | Recommendation + confidence + reasoning trail | All | P0 |
| F-07 | Report generation & export (PDF/MD/share link) | Pro+ | P0 |
| F-08 | Maps & geospatial view | Pro+ | P1 |
| F-09 | Timeline / run history & diff | Pro+ | P1 |
| F-10 | Collaboration (comments, mentions, sharing) | Team+ | P1 |
| F-11 | Simulation / what-if | Pro+ | P1 |
| F-12 | Billing & metering (Stripe) | All | P0 |
| F-13 | Admin console (users, usage, flags, audit) | Internal/Enterprise | P1 |
| F-14 | Public REST API + API keys | Team+ | P1 |
| F-15 | Module SDK & registry | Internal→Partners | P2 |
| F-16 | Knowledge memory (reuse prior evidence) | Pro+ | P2 |
| F-17 | Notifications (email/in-app, run complete) | All | P1 |
| F-18 | Data-source connectors framework | Internal | P0 |

## 2.4 Primary Workflow

```mermaid
flowchart TD
    A[User creates Decision] --> B[Guided intake: module-specific inputs]
    B --> C[Start Decision Run]
    C --> D[Planner Agent builds research plan]
    D --> E[Parallel Research Agents gather Evidence]
    E --> F[Fact Checker verifies evidence]
    F --> G[Reasoning Agent synthesizes claims]
    G --> H[Reviewer Agent audits for gaps/bias]
    H --> I[Report Writer produces report + confidence]
    I --> J{High-impact?}
    J -- yes --> K[Optional human review gate]
    J -- no --> L[Publish result]
    K --> L
    L --> M[User explores evidence, exports, simulates]
```

## 2.5 User Stories & Acceptance Criteria

> Format: **As a** {persona} **I want** {capability} **so that** {value}. AC in Given/When/Then.

### F-03 Create Decision
**As a** buyer **I want** a guided intake **so that** I provide the right inputs without expertise.
- **AC1** *Given* a chosen module, *when* I open intake, *then* I see only fields relevant to that module with validation and help text.
- **AC2** *Given* required fields missing, *when* I submit, *then* the run is blocked with inline errors.
- **AC3** *Given* a valid address, *when* I submit, *then* the system resolves it to canonical coordinates and confirms before running.

### F-04 Decision Run
**As a** user **I want** the system to research and reason **so that** I get a verdict I can trust.
- **AC1** *Given* a started run, *when* processing, *then* I see live progress per stage (planning, researching, verifying, reasoning, writing).
- **AC2** *Given* a source fails/times out, *when* the run continues, *then* the missing source is recorded and confidence is adjusted (no silent failure).
- **AC3** *Given* completion, *then* every claim links to ≥1 evidence item; unbacked claims are prohibited.
- **AC4** *Given* completion, *then* an overall confidence (0–100) and a per-claim confidence are shown with methodology.

### F-06 Recommendation & Reasoning Trail
- **AC1** The verdict is one of the module's defined outcomes (e.g. Buy / Caution / Avoid).
- **AC2** The reasoning trail shows the logical steps from evidence → claims → verdict.
- **AC3** The user can expand any claim to see supporting *and* contradicting evidence.

### F-07 Report Export
- **AC1** Export to PDF and Markdown preserves sources and confidence.
- **AC2** A share link can be revoked; access respects permissions.
- **AC3** Exported reports carry a version + generation timestamp + disclaimer.

### F-11 Simulation
- **AC1** User can clone a run and change ≥1 input; the system re-runs only affected analysis where possible.
- **AC2** Results show a diff vs the base run.

### F-02 RBAC
- **AC1** Roles: Owner, Admin, Editor, Viewer, Billing (see §2.7).
- **AC2** A Viewer cannot start runs or edit; enforced server-side, not just UI.

*(Full story set for F-01, F-05, F-08–F-18 follows the same pattern; abbreviated here for density.)*

## 2.6 Permissions Matrix

| Action | Owner | Admin | Editor | Viewer | Billing |
|--------|:-:|:-:|:-:|:-:|:-:|
| Manage org/billing | ✅ | ✅ | ❌ | ❌ | ✅(billing only) |
| Manage members/roles | ✅ | ✅ | ❌ | ❌ | ❌ |
| Create/edit decisions | ✅ | ✅ | ✅ | ❌ | ❌ |
| Start decision run | ✅ | ✅ | ✅ | ❌ | ❌ |
| View decisions/reports | ✅ | ✅ | ✅ | ✅ | ❌ |
| Export/share | ✅ | ✅ | ✅ | ❌ | ❌ |
| Manage API keys | ✅ | ✅ | ❌ | ❌ | ❌ |
| View audit log | ✅ | ✅ | ❌ | ❌ | ❌ |

## 2.7 Edge Cases

| Case | Expected behavior |
|------|-------------------|
| Ambiguous/invalid address | Offer candidates; require disambiguation before run |
| Zero evidence found | Return "insufficient evidence", low confidence, no false verdict |
| Conflicting evidence | Surface conflict explicitly; reflect in confidence; never hide |
| Source rate-limited/down | Degrade gracefully; mark source unavailable; note impact |
| Stale data | Show data-as-of timestamp; flag if beyond freshness threshold |
| User quota exceeded | Block new runs with upgrade path; existing runs finish |
| Concurrent edits | Presence + last-write-wins with conflict notice (v1) |
| Extremely long run | Enforce max wall-clock; checkpoint; allow resume/partial report |
| PII in inputs | Minimize, encrypt, exclude from prompts sent to third-party LLMs where feasible |

## 2.8 Failure States (User-Facing)

| State | Message principle | Recovery |
|-------|-------------------|----------|
| Run failed (system) | Honest, no blame, no fabricated result | Auto-retry + manual retry; credits not consumed on system failure |
| Partial result | "We couldn't reach N sources" with impact | Offer re-run of missing parts |
| LLM error/timeout | Transparent; never invent | Fallback model; retry with backoff |
| Payment failed | Clear, non-punitive | Grace period, retry, dunning |

## 2.9 Non-Functional Requirements

| NFR | Target |
|-----|--------|
| **Availability** | 99.9% core API (enterprise SLA higher) |
| **Latency** | UI p95 < 300ms for reads; run start ack < 2s |
| **Decision run time** | Shallow < 60s; deep < 10 min (async, streamed) |
| **Scalability** | Horizontal; 10k concurrent runs target at scale |
| **Durability** | Evidence & reports 11-nines object storage; PITR DB |
| **Security** | See [Security](10-security.md): encryption in transit/at rest, RBAC, audit |
| **Privacy** | Data isolation per tenant; GDPR/CCPA-ready; data export & deletion |
| **Observability** | Tracing across agents; per-run cost & token accounting |
| **Explainability** | 100% of claims source-linked; confidence methodology documented |
| **Accessibility** | WCAG 2.2 AA |
| **Cost** | Per-run token/API cost tracked & capped per plan |
| **i18n** | Architecture i18n-ready; English first |

## 2.10 Out of Scope (v1)
Native mobile apps, offline mode, on-prem (enterprise phase), CRDT real-time co-editing, automated trading/financial-transaction execution (advisory only — never executes trades or transfers).
