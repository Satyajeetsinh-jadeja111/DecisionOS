# 14 — Roadmap, Milestones & Sprints (V2 Lean)

## 14.1 The four phases
```mermaid
flowchart LR
    MVP[MVP\nProperty, trustworthy] --> BETA[Beta\nScale trust + monetize]
    BETA --> ENT[Enterprise\nteams, security, SLA]
    ENT --> PLAT[Platform\nmulti-domain]
```
**Gate between phases = evidence, not time.** We do not start Platform work until PMF is demonstrated in Beta.

| Phase | Goal | Exit gate |
|-------|------|-----------|
| **MVP** | Best possible "Should I buy this property?" | Users complete reports, rate evidence credible, **measured low hallucination rate**, repeat usage |
| **Beta** | Grow trust + revenue | Paying users, positive outcome data, stable quality metrics, unit-cost within target |
| **Enterprise** | Sell to teams/orgs | SSO, richer RBAC, audit export, SLA, security review passed |
| **Platform** | Second+ domains | A 2nd domain shipped via the additive path; only *then* consider SDK/graph/agents |

## 14.2 MVP milestones (build order)
```mermaid
gantt
    dateFormat YYYY-MM-DD
    title DecisionOS MVP
    section Foundation
    M0 Foundations + Auth + Tenancy   :m0, 2026-08-11, 21d
    section Core
    M1 Pipeline + Property (thin)     :m1, after m0, 28d
    M2 Trust + Explainability + Eval  :m2, after m1, 28d
    section Trust to ship
    M3 Safety + Cost + Outcomes       :m3, after m2, 21d
    M4 Polish + Billing + Launch      :m4, after m3, 21d
```

| Milestone | Delivers | Exit criteria |
|-----------|----------|---------------|
| **M0** | Monorepo, CI (incl. eval gate stub), `api`+`worker`, Docker, auth, multi-tenant + RLS (api & worker) | Logged-in user sees empty dashboard; cross-tenant test passes |
| **M1** | Domain config + 4-role pipeline + 3 connectors + evidence persistence + run state-machine + SSE | A property returns evidence + a verdict + a basic report, end-to-end |
| **M2** | Trust Layer (bands/signals) + Explainability Layer (all sections) + Evaluation subsystem (golden set + regression + hallucination checks) | Reports are fully explainable; eval regression gates CI; bands computed by rubric |
| **M3** | AI Safety subsystem + Cost Governance + remaining connectors (→5–8) + Outcome feedback | Injection/PII controls live; budgets enforced; outcomes captured; connectors health-monitored |
| **M4** | Billing + quotas + share/export + polish + a11y + launch readiness | Users can pay, run within quota, share reports; quality metrics green |

## 14.3 Sprint plan (2-week; M0–M2 detailed)

> Each sprint: **Objectives · Tasks · Deliverables · Dependencies · Acceptance.**

### M0.1 — Repo, CI, skeleton
- **Obj:** monorepo + `api`+`worker` + CI + Docker + observability baseline.
- **Deliv:** green CI (lint/type/test + eval-gate placeholder), deployable skeleton.
- **Acc:** commit → preview deploy; health endpoints; structured logs with `run_id`.

### M0.2 — Auth & tenancy
- **Obj:** auth (JWT + refresh rotation + OAuth), org/membership, minimal RBAC, RLS in api **and** worker.
- **Deliv:** working auth; tenant isolation.
- **Acc:** Viewer can't run; **automated cross-tenant isolation test passes** (incl. a worker task).

### M1.1 — Domain config + data model
- **Obj:** Property domain config (intake, checklist, report template, verdict space); Alembic migrations for the full schema.
- **Acc:** create a property decision with validated inputs; schema matches [05](05-data-model.md).

### M1.2 — Pipeline skeleton + 3 connectors
- **Obj:** 4-role pipeline; gateway (thin, routing + budget stub); 3 connectors (as tools); evidence persistence; run state-machine + reaper; SSE.
- **Acc:** end-to-end run produces evidence + candidate verdict + basic report; connector failure degrades gracefully (no silent fail; no fabricated verdict).

### M2.1 — Trust Layer
- **Obj:** deterministic band rubric + six trust signals + coverage map; verdict×band gating incl. Insufficient-Evidence.
- **Acc:** bands match the rubric on fixtures; Insufficient withholds the verdict.

### M2.2 — Explainability Layer
- **Obj:** report assembly with all mandatory sections; citation resolution; conflict rendering.
- **Acc:** every claim resolves to evidence; unresolved → dropped/flagged; all sections present (or explicit "none").

### M2.3 — Evaluation subsystem
- **Obj:** golden dataset v1 + regression harness + prompt eval + hallucination checks + human-review console.
- **Acc:** eval regression **blocks** a deliberately-worsened prompt in CI; hallucination metric reported.

*(M3/M4 sprints follow the plan in §14.2; cross-cutting tracks — tests, safety, eval, a11y, docs — are part of every ticket's Definition of Done.)*

## 14.4 Definition of Done (global)
Tested (unit+integration) · **passes eval regression** · documented · observable (`run_id` traces + cost) · secure (authz + RLS + validation) · accessible (AA) · safe (untrusted content handled) · behind a flag if risky.

## 14.5 Risks & mitigations
| Risk | Mitigation |
|------|-----------|
| **We ship confident but wrong verdicts** (trust-killer) | Evaluation subsystem + hallucination guard + Insufficient-Evidence gate + human review |
| Data-source ToS/licensing | Legal review per source; license metadata; export gating; category-level design so a source is swappable |
| LLM cost blowout | Cost Governance subsystem (budgets, routing, caching, admission control) |
| Prompt injection / PII leak | AI Safety subsystem as a first-class layer |
| Connector unreliability | Retries, health checks, auto-degrade, `source_unavailable` markers |
| Over-engineering creep | This blueprint; deferred list in [00](00-README.md); migration gates in [17](17-migration-path.md) |
| Small team overload | Only 2 services, 1 DB, managed infra; ruthless scope |

## 14.6 Assumptions (explicit)
- Pre-PMF startup, small team, cost-sensitive (given).
- 5–8 licensable Property sources exist for the launch geography.
- Frontier LLMs are adequate for bounded property reasoning with tools.
- Users will trust an AI recommendation **if** it shows verified evidence and its limits.
- Single region and 99.5% availability are acceptable until Enterprise.

## 14.7 Open architectural decisions
Carried from [00](00-README.md): durable job runner choice (start DB+Redis state-machine), the specific 5–8 sources, LLM provider selection, export-format priority, human-review trigger policy, managed-cloud vendor. **All resolvable without blocking M0/M1.**
