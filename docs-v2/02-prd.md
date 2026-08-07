# 2 — Product Requirements (V2 Lean)

## 2.1 Scope
The **Property Intelligence MVP** answering *"Should I buy this property?"* Multi-tenant from day one (so Beta/Enterprise need no rewrite), but only one domain, self-serve.

## 2.2 Domain language
| Term | Meaning |
|------|---------|
| **Decision** | A user's question about one property ("Should I buy 12 Oak St?"). |
| **Report Run** | One execution of the pipeline producing a report. A decision can have several runs (re-run, refreshed data). |
| **Evidence** | An atomic sourced fact with metadata (source, freshness, tier). |
| **Finding / Claim** | A verified assertion in the report, backed by evidence. |
| **Verdict** | Buy · Buy with caution · Do not buy · **Insufficient evidence**. |
| **Confidence band** | High · Medium · Low · Insufficient (see [06](06-trust-and-explainability.md)). |
| **Domain config** | The lightweight, code-level description of the Property domain (intake fields, checklist, connectors, report template). *Not* an SDK. |

## 2.3 Feature catalog (V2)

| ID | Feature | Priority |
|----|---------|----------|
| F-01 | Auth (email+password, OAuth sign-in, sessions) | P0 |
| F-02 | Multi-tenant accounts (org + membership; RBAC minimal) | P0 |
| F-03 | Create a property decision (guided intake: address + key inputs) | P0 |
| F-04 | Report Run pipeline (Plan → Research → Reason+Verify → Report) | P0 |
| F-05 | Evidence view (sourced facts, tier, freshness, snapshot link) | P0 |
| F-06 | Explainable report (Why / Why-not / conflicts / assumptions / unknowns / risks / next actions) | P0 |
| F-07 | Confidence bands + Trust signals surfaced | P0 |
| F-08 | Shareable report (revocable link) + PDF export | P0 |
| F-09 | Run progress streaming (live stages) | P0 |
| F-10 | Outcome feedback capture (did you buy? how did it go?) | P0 |
| F-11 | Billing & usage limits (Stripe, credits/quota) | P1 |
| F-12 | Run history for a decision (re-run, compare) | P1 |
| F-13 | Notifications (email: report ready) | P1 |
| F-14 | Admin/ops console (usage, audit, quality dashboards) | P1 |
| F-15 | Maps view of the property + hazard/context overlays | P2 |

**Explicitly out of scope (future roadmap):** other domains, module SDK, marketplace, public API, advanced simulation/what-if, graph-powered cross-decision insights, real-time collaboration, mobile-native apps.

## 2.4 Primary workflow

```mermaid
flowchart TD
    A[User: enter property address + inputs] --> B[Validate + resolve address]
    B --> C[Start Report Run - async]
    C --> D[PLAN: build research checklist]
    D --> E[RESEARCH: call connectors as tools, in parallel]
    E --> F[REASON + VERIFY: corroborate, tier, resolve conflicts]
    F --> G[TRUST: compute confidence band + signals]
    G --> H{Enough evidence on critical items?}
    H -- no --> I[Verdict = Insufficient Evidence]
    H -- yes --> J[Verdict + reasoning]
    I --> K[REPORT: explainable report]
    J --> K
    K --> L[User reads, shares, exports]
    L --> M[Later: outcome feedback captured]
```

## 2.5 User stories & acceptance criteria (P0)

### F-03 Create decision
*As a buyer I want a simple intake so I can get a report without expertise.*
- AC1: Only Property-relevant fields shown (address required; optional: budget, intended use, notes).
- AC2: Invalid/ambiguous address → candidate list; user disambiguates before run.
- AC3: On submit, a canonical property + coordinates are confirmed.

### F-04 Report Run
*As a buyer I want the system to research and reason so I get a trustworthy verdict.*
- AC1: Run executes the 4 stages; live progress shown ([F-09]).
- AC2: Any connector failure is recorded (not silent); its absence is reflected in Trust signals and may lower the band.
- AC3: Every claim in the output links to ≥1 evidence item; **unbacked claims are prohibited.**
- AC4: If critical checklist items lack credible evidence → verdict = **Insufficient Evidence** (no forced recommendation).

### F-06 Explainable report
- AC1: The report contains all sections: **Why, Why-not, Evidence, Conflicting evidence, Assumptions, Unknowns, Risks, Recommended next actions.**
- AC2: Every risk and every "why/why-not" point cites its evidence.
- AC3: Conflicting evidence is shown side-by-side, never hidden.

### F-07 Confidence & Trust
- AC1: Verdict shows a band (High/Medium/Low/Insufficient) with a one-line reason.
- AC2: Trust signals (source quality, corroboration, freshness, completeness, conflicts) are viewable.
- AC3: Band is computed by the documented rubric ([06](06-trust-and-explainability.md)), not the model's free choice.

### F-10 Outcome feedback
- AC1: After a report, and via later follow-up, the user can answer: *Did you follow the recommendation? What happened? Would you decide the same again?*
- AC2: Responses are stored linked to the run for evaluation ([07](07-evaluation-and-outcomes.md)); optional/non-blocking.

## 2.6 Permissions (minimal RBAC)
| Action | Owner | Member | Viewer |
|--------|:-:|:-:|:-:|
| Manage billing/org | ✅ | ❌ | ❌ |
| Create/run decisions | ✅ | ✅ | ❌ |
| View reports | ✅ | ✅ | ✅ |
| Share/export | ✅ | ✅ | ❌ |

*(Editor/Admin/Billing role granularity is deferred to Beta; three roles suffice for V2 while keeping the schema RBAC-ready.)*

## 2.7 Edge cases
| Case | Behavior |
|------|----------|
| Ambiguous address | Disambiguate before running |
| Zero/low evidence | Verdict = Insufficient Evidence; explain what's missing |
| Conflicting evidence | Surface conflict; lower confidence; never hide |
| Source down/rate-limited | Degrade gracefully; mark unavailable; reflect in Trust |
| Stale data | Show "as-of" date; flag if beyond freshness threshold |
| Over quota | Block new run with upgrade path; running runs finish |
| Malicious/prompt-injection content in a source | Sanitized + treated as data; never as instructions ([08](08-safety-and-security.md)) |
| PII in inputs | Minimized, protected, handled per PII policy ([08](08-safety-and-security.md)) |

## 2.8 Failure states (honest)
| State | Principle | Recovery |
|-------|-----------|----------|
| Run failed (system) | Never fabricate a verdict | Retry; credits not consumed on system failure |
| Partial evidence | Say what's missing + impact | Re-run missing parts |
| LLM error | Fallback model, then honest failure | Backoff/retry |

## 2.9 Non-functional requirements (right-sized)
| NFR | V2 target | Note |
|-----|-----------|------|
| Availability | 99.5% | Single region acceptable pre-PMF |
| UI reads p95 | < 400ms | |
| Run start ack | < 2s (async) | Report completes async |
| Report time | shallow < 90s; deep < ~8 min | Streamed |
| Concurrency | tens of concurrent runs | **Not** 10k — admission control caps it ([09](09-cost-governance.md)) |
| Explainability | 100% claims sourced | Non-negotiable |
| Safety | Prompt-injection + PII controls | First-class ([08](08-safety-and-security.md)) |
| Evaluation | Golden-set regression on every prompt/model change | First-class ([07](07-evaluation-and-outcomes.md)) |
| Cost | Per-report cost within target, capped | ([09](09-cost-governance.md)) |
| Accessibility | WCAG 2.2 AA | |
| Privacy | Tenant isolation; GDPR export/delete | |

---
### Why / Alternatives / Trade-offs / Migration
- **Why so few features:** each feature is a thing to evaluate and keep safe; MVP includes only what proves trust + value.
- **Alternatives:** a broader feature set (collaboration, API, simulation) — deferred to avoid diluting quality.
- **Trade-offs:** less impressive surface area; faster path to a *trustworthy* product.
- **Migration:** multi-tenant + RBAC-ready schema means Team/Enterprise features are additive.
