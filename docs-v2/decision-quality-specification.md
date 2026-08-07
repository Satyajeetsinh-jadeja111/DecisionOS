# Decision Quality Specification — DecisionOS

> **What makes an AI recommendation acceptable to ship to a user.** This is the contract the pipeline must satisfy before any report reaches a customer. It operationalizes the product principles (*evidence over opinions, trust over speed, safety over automation*) into checkable rules. It is enforced by the `trust`, `explain`, `eval`, and `safety` packages and by CI. Baseline: V2 Lean. Date: 2026-08-07.

---

## 1. Definitions of quality

### 1.1 Evidence quality
Each evidence item is acceptable only if it has: a **statement**, a **source** with a **tier**, an **`observed_at`** timestamp (freshness), a **license**, a **raw snapshot reference**, and — for extracted facts — a **quoted source span** supporting it. Evidence lacking a source or span is **not admissible** into a claim.

### 1.2 Source credibility (tiers)
| Tier | Examples | Rule |
|------|----------|------|
| **T1 Primary/official** | Registry, court, official hazard map | Can stand alone for a critical item |
| **T2 Verified commercial** | Licensed valuation/data feeds | Can stand alone; corroboration preferred |
| **T3 Secondary** | Established news/aggregators | Needs corroboration for critical items |
| **T4 Unverified** | Listing copy, forums, single blog | **Never** sufficient alone for a critical item; context only |

### 1.3 Conflicting evidence
Conflicts are **never hidden**. Each conflict is classified:
- **Blocking** — contradiction on a *critical* item that changes the verdict (e.g. "lien exists" vs "no lien"). Unresolved blocking conflict → the item is `MISSING` → **Insufficient Evidence**.
- **Non-blocking** — contradiction on a non-critical item or one that doesn't change the verdict → surfaced as a risk, lowers the band.

### 1.4 Reasoning quality
- Every **claim** links to supporting and (if any) contradicting evidence.
- The verdict follows from the claims by an explicit, inspectable rationale.
- **No claim without evidence** — a hard invariant, enforced in `explain`.
- Reasoning must address **all critical checklist items** or mark them unknown.

### 1.5 Explainability (mandatory report sections)
A report is incomplete unless it contains, each with citations: **Recommendation (verdict + band + reason)**, **Why**, **Why not**, **Evidence**, **Conflicting evidence**, **Assumptions**, **Unknowns**, **Risks**, **Recommended next actions**. Empty sections must be *explicitly* stated as "none identified," never omitted.

### 1.6 Confidence bands (authoritative determination)
Computed by the deterministic rubric in [06 §A.4](06-trust-and-explainability.md) — **never chosen by a model**:
- **High** — all critical items STRONG (≥2 independent sources incl. ≥1 T1/T2, fresh), no blocking conflicts.
- **Medium** — all critical items ≥ WEAK, only non-blocking conflicts.
- **Low** — ≥1 critical item WEAK-only (single/weak source or stale) and none MISSING.
- **Insufficient** — any critical item MISSING or unresolved blocking conflict → **verdict withheld**.

### 1.7 Unknowns
Any critical checklist item not covered at ≥ WEAK is an **Unknown**, listed with *why it matters* and *how the user could resolve it* (a next action).

### 1.8 Assumptions
Any assumption the analysis relied on (e.g. "intended as primary residence," "standard financing," "asking price as listed") is stated explicitly so the user can correct it.

---

## 2. Human review triggers
A run is routed to the **human-review queue** ([07](07-evaluation-and-outcomes.md)) — and, at Beta+, *held* pending approval — when any of:
- Verdict is **Do not buy** on the basis of a **single T1/T2 source** (high-impact, low-corroboration).
- A **blocking conflict** was auto-resolved by the pipeline (verify the resolution).
- **Safety** flagged a prompt-injection or heavy-redaction event during the run.
- The run is in the **evaluation sample** (N% random) for ongoing quality measurement.
- **Cost/behavior anomaly** (e.g. budget truncation, excessive re-research).
- User explicitly requests review (Beta+).

> MVP: review is **asynchronous spot-audit** (doesn't block delivery). Beta+: high-impact triggers **block** delivery until approved. Rationale: *safety over automation*, right-sized to team capacity.

---

## 3. When the system must REFUSE to answer
DecisionOS returns **"Insufficient Evidence to decide"** (no verdict) — and clearly explains what's missing — when:
1. Any **critical checklist item is MISSING** (no credible evidence).
2. An **unresolved blocking conflict** exists on a critical item.
3. Core sources for a critical item were **unavailable** and no acceptable substitute was found.
4. The input could not be resolved to a **specific, real property**.
5. Data for a critical item is **stale beyond its hard threshold** and cannot be refreshed.

DecisionOS **refuses entirely** (error, not a verdict) when:
- Inputs are **out of scope** (not a "should I buy this property?" question).
- **Safety** blocks the run (e.g. detected attempt to weaponize the pipeline).
- Required inputs are **missing/invalid** after prompting.

**Principle:** *We would rather say "we don't know" than be confidently wrong.* A withheld verdict is a successful, trustworthy outcome — not a failure.

---

## 4. Quality checklist — BEFORE report generation
The pipeline must pass all of these before the Report Generator runs:
- [ ] Every critical checklist item has a coverage status (STRONG/WEAK/MISSING).
- [ ] Every claim resolves to ≥1 admissible evidence item (source + span).
- [ ] No T4 source is the sole basis for a critical claim.
- [ ] All conflicts are detected and classified (blocking/non-blocking).
- [ ] Confidence band computed by the rubric; verdict∈ allowed bands for that verdict.
- [ ] If any critical item MISSING/blocking-conflict → verdict = Insufficient Evidence.
- [ ] Freshness checked; stale critical data flagged or refreshed.
- [ ] Per-run cost within budget (or truncation explicitly recorded).
- [ ] Safety: all fetched content sanitized; no unresolved injection flag on used evidence.

## 5. Quality checklist — BEFORE report export / share
Before a report is exported (PDF) or shared via public link:
- [ ] Report contains **all mandatory sections** ([1.5]); empty ones explicitly stated.
- [ ] 100% of factual sentences resolve to a citation; unresolved sentences dropped/flagged.
- [ ] Data-as-of timestamps and the confidence band are present.
- [ ] **Disclaimer** present ("decision support, not licensed legal/financial advice").
- [ ] **Licensing honored** — no evidence content is redistributed beyond its license terms; share link respects it ([10](10-connectors.md)).
- [ ] **PII review** — no third-party PII exposed beyond what the report legitimately requires ([08](08-safety-and-security.md)).
- [ ] Share links are revocable and time-scoped.

---

## 6. Evaluation metrics (quality bar)
Tracked continuously ([07](07-evaluation-and-outcomes.md)); release gates in **bold**:
| Metric | Definition | Gate |
|--------|------------|------|
| **Claim groundedness** | % claims resolving to a real, quoted source | **= 100%** (any failure blocks release) |
| **Hallucination rate** | % claims with no valid supporting evidence | **= 0%** on golden set |
| Verdict match | % golden cases with correct verdict/band | ≥ agreed baseline; **no regression** |
| Critical-evidence recall | % expected critical facts found | ≥ baseline |
| Conflict surfacing | % known conflicts surfaced | **= 100%** on golden set |
| Insufficient precision | % "Insufficient" that were correct to withhold | ≥ baseline |
| Safety catch rate | % seeded injection/PII cases caught | **≥ baseline** |
| Cost per report | from gateway | within target |
| Decision accuracy | from outcomes (as data accrues) | monitored (guardrail) |

## 7. Regression testing requirements
- **Every** PR that touches prompts, the pipeline, the trust rubric, connectors, or safety **must run the golden-set regression** in CI.
- A regression on any **gated** metric (bold above) **blocks merge** — treated exactly like a failing unit test.
- Baselines are versioned; changing a baseline requires explicit review and a note (why the new baseline is acceptable).
- Failed/surprising **live** runs and **outcome** mismatches are promoted into the golden set (the set compounds).
- Model or prompt changes require a **model-comparison run** (quality/cost/latency) before adoption.

---
### Why / Alternatives / Trade-offs / Migration
- **Why a formal spec:** "quality" must be checkable, not a vibe; this makes it CI-enforceable and audit-ready.
- **Alternatives:** rely on reviewer judgment per release — rejected: not repeatable, doesn't scale, no regression safety.
- **Trade-offs:** strict gates (100% groundedness, refuse-when-unsure) reduce answer coverage and can slow releases — the correct trade for a trust product.
- **Future migration:** the same spec extends to new domains (each defines its own critical checklist) and feeds the future calibrated-confidence model ([17](17-migration-path.md)).
