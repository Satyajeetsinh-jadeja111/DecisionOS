# Engineering Readiness Review — DecisionOS

> **Question this document answers:** *Is DecisionOS ready for a small team to begin implementation?*
> Reviewer: CTO / Principal Engineer · Baseline: V2 Lean (frozen v2.0.0) · Date: 2026-08-07 · Method: review of all `docs-v2/` docs, ADRs, Founder Pack, Quality Spec, and Sprint 0 plan.

Scoring: **1–5** (1 = not started, 3 = adequate to start, 5 = excellent). A category is **Sprint-0-ready at ≥ 3**.

## Scorecard

| # | Category | Score | Verdict |
|---|----------|:----:|---------|
| 1 | Architecture completeness | **4.5** | Ready |
| 2 | Security readiness | **4.0** | Ready |
| 3 | Development readiness | **4.0** | Ready |
| 4 | Testing readiness | **3.5** | Ready |
| 5 | Operational readiness | **3.5** | Ready |
| 6 | Documentation quality | **4.5** | Ready |
| 7 | Maintainability | **4.5** | Ready |
| 8 | Risk level (controls in place) | **4.0** | Acceptable |
| 9 | Cost readiness | **3.5** | Ready |
| 10 | Product readiness | **4.0** | Ready |
| | **Overall** | **4.0 / 5** | **GO for Sprint 0** |

---

## 1. Architecture completeness — 4.5
- **Strengths:** Coherent, lean, and internally consistent after two review passes; every major decision has an ADR; clear package boundaries; the migration path proves nothing is a dead end. The V1 contradiction cluster (missing tables, confidence-scale mismatch, worker-RLS gap) is resolved in V2.
- **Gaps:** Embedding model/dimensions (OQ-3) and the durable-runner details are settled *enough* to start (DB state-machine); the connector set (OQ-1) is defined at the category level, not vendor level.
- **To close before M1:** OQ-1, OQ-3.

## 2. Security readiness — 4.0
- **Strengths:** AI Safety is a first-class subsystem (injection, PII, egress/SSRF, output validation); RLS with a non-privileged role enforced in **both** runtimes, proven by a required isolation test; auth uses Argon2id + rotating refresh with reuse detection; audit logging; encryption in transit/at rest.
- **Gaps:** MFA is Beta; a formal PII data-flow map and DPAs depend on the chosen LLM/data vendors (OQ-2); no pen-test yet (appropriate at this stage).
- **To close:** finalize the PII policy specifics once OQ-2 is decided; schedule a security review before public launch (M4).

## 3. Development readiness — 4.0
- **Strengths:** Sprint 0 is fully task-broken with estimates, dependencies, DoD, and acceptance criteria; folder structure, coding standards, and boundary rules are specified and lint-enforceable; two-runtime model is simple to run locally.
- **Gaps:** Team size/velocity assumed (2 engineers, ~10 pts/wk) — validate against the actual team; managed-cloud vendor (OQ-4) needed before the first prod deploy.
- **To close:** confirm team + OQ-4 in week 1.

## 4. Testing readiness — 3.5
- **Strengths:** Test pyramid defined; ephemeral-Postgres integration; the tenant-isolation test is a hard gate; the eval-gate is wired into CI from Sprint 0 (placeholder) and becomes binding in M2; deterministic-test rule.
- **Gaps:** The **golden dataset doesn't exist yet** — it's built in M2 and is the single most important quality asset; hallucination/groundedness gates can't truly bite until then.
- **To close:** treat golden-set creation (M2.3) as a top priority; begin collecting candidate cases during M1.

## 5. Operational readiness — 3.5
- **Strengths:** Right-sized ops (managed Postgres/Redis/S3, container host, no K8s); health/ready endpoints, structured logging, tracing, error tracking, backups/PITR, and a reaper for stuck runs are all specified.
- **Gaps:** On-call/alerting thresholds not yet concrete; DR restore drill not yet scheduled; cost/anomaly dashboards are designed but unbuilt (M3).
- **To close:** define alert thresholds and a first restore drill during M0/M1.

## 6. Documentation quality — 4.5
- **Strengths:** Unusually complete for pre-implementation — 18 blueprint docs, 15 ADRs, Founder Pack, Quality Spec, Freeze, and Sprint 0 plan, all cross-linked, each with Why/Alternatives/Trade-offs/Migration. Change-management process is explicit.
- **Gaps:** Per-package READMEs and the getting-started runbook are Sprint 0 tasks (J1–J2), not yet written.

## 7. Maintainability — 4.5
- **Strengths:** Minimal surface area (2 services, 1 datastore, 4 AI roles, 5–8 connectors); enforced boundaries; single choke points (`llm_gateway`, `store`) make cross-cutting change safe; deferral discipline prevents complexity creep.
- **Gaps:** The gateway and `store` are critical shared components — must be kept modular (noted in ADR-0009) and well-tested.

## 8. Risk level — 4.0 (acceptable)
Principal residual risks and their controls:
| Risk | Control | Residual |
|------|---------|----------|
| Confidently-wrong verdicts (trust-killer) | Eval subsystem + groundedness/hallucination gates + Insufficient-Evidence refusal + human review | Med→Low **once golden set exists** |
| Cross-tenant leak | RLS + non-privileged role + isolation test gate | Low |
| Prompt injection / PII leak | Safety subsystem at the gateway boundary | Med (verify with seeded eval cases) |
| LLM/connector cost blowout | Cost Governance (budgets, routing, caching, admission control) | Low→Med (validate real costs in M1) |
| Data-source ToS/licensing | Category-level design + license metadata + export gating + legal review (OQ-1/OQ-7) | Med until OQ resolved |

## 9. Cost readiness — 3.5
- **Strengths:** Cost Governance is a designed subsystem (per-run/tenant budgets, LLM routing, caching, admission control, metering); cost-per-report is a tracked guardrail.
- **Gaps:** Actual per-report cost is unknown until the pipeline runs on real sources (M1); provider pricing (OQ-2) affects routing choices.
- **To close:** measure real cost-per-report early in M1 and validate the plan-limit economics.

## 10. Product readiness — 4.0
- **Strengths:** Scope is frozen and narrow; a single, well-justified North Star; MVP in/out lists are explicit; quality bar is a binding spec; personas and non-targets are clear.
- **Gaps:** Pricing is a hypothesis to validate; launch geography (OQ-7) still open and it gates source selection.

---

## Remaining risks to watch (top 5)
1. **No golden dataset yet** — the quality gates are only as real as the golden set (M2). *Start collecting cases now.*
2. **Open questions OQ-1/2/3/7** — sources, LLM providers, embeddings, geography. *Do not block Sprint 0, but must land before/early in M1.*
3. **Real unit economics unproven** — validate cost-per-report in M1 before scaling usage.
4. **Safety efficacy unmeasured** — seed injection/PII cases into the eval set to prove the controls catch them.
5. **Team velocity assumption** — Sprint 0 estimate assumes ~2 engineers; recalibrate to the real team.

## Recommendation

> **GO — begin Sprint 0 now.** ✅

The architecture is stable and frozen, scope is fixed, decisions are documented with rationale, and the foundational risks (tenancy, safety, cost, quality) have *designed controls* with enforcement points. **Sprint 0 (foundations) has no dependency on the open questions**, so implementation can start immediately.

**Conditions carried into M1 (not blockers for Sprint 0):**
1. Resolve **OQ-1 (sources), OQ-2 (LLM providers), OQ-3 (embeddings), OQ-7 (geography)** before M1.2.
2. Decide **OQ-4 (cloud vendor)** in Sprint 0 week 1 (needed for the first prod deploy).
3. **Begin assembling the golden dataset** during M1 so M2's quality gates are meaningful.
4. **Measure real cost-per-report** in M1 and confirm the economics.

Re-run this readiness review at the **M1→M2 boundary**, when the golden set and real costs exist — that is the point at which the trust/quality gates become truly binding.

---
### Why / Alternatives / Trade-offs / Migration
- **Why review before building:** a structured go/no-go prevents starting with hidden gaps; scoring makes the decision defensible and re-runnable.
- **Alternatives:** start coding immediately with no review — rejected: risks discovering foundational gaps mid-build.
- **Trade-offs:** the review takes time and surfaces uncomfortable open questions — that is its value.
- **Migration:** this document is a template; re-run it at each phase gate (M1→M2, MVP→Beta, Beta→Enterprise) to decide whether to proceed.
