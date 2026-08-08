# 7 — Evaluation & Outcome Feedback (V2 Lean)

> A trust product that can't measure its own accuracy is flying blind. Evaluation is a **first-class subsystem with its own sprint**, and the outcome loop is the only path to ever calibrating confidence.

---

## Part A — Evaluation Subsystem (`eval` package)

### A.1 What it does
Continuously answers: *"Did a change (prompt, model, connector, rubric) make DecisionOS better or worse?"* — before it reaches users.

### A.2 Components
| Component | Purpose |
|-----------|---------|
| **Golden datasets** | Curated property cases with expert-reviewed expected verdicts, expected critical evidence, and known pitfalls |
| **Regression testing** | Re-run golden cases on every prompt/model/rubric change; block merges on regression |
| **Prompt evaluation** | Per-role prompt tests (Planner completeness, extraction accuracy, reasoning faithfulness, report section coverage) |
| **Model comparison** | Run the same golden set across candidate models; compare quality/cost/latency |
| **Quality metrics** | See A.4 |
| **Hallucination tracking** | Automated + sampled checks that every claim resolves to real evidence and quotes it |
| **Human review workflow** | Reviewers grade sampled live runs; feeds metrics + golden set |

### A.3 How it runs
```mermaid
flowchart LR
    G[Golden dataset] --> R[Run pipeline in eval mode]
    R --> M[Compute metrics]
    M --> C{Regression vs baseline?}
    C -- worse --> BLOCK[Fail CI / block release]
    C -- ok --> PASS[Allow release + record baseline]
    LIVE[Sampled live runs] --> HR[Human review queue]
    HR --> M
    HR --> G2[Promote hard cases into golden set]
```
- **In CI:** golden-set regression + prompt eval on every PR touching prompts/pipeline/rubric.
- **Offline/nightly:** model comparison, larger eval batches, hallucination sweeps.
- **In production:** sample N% of runs into the human-review queue.

### A.4 Quality metrics
| Metric | Definition | Target direction |
|--------|------------|------------------|
| **Verdict match** | % golden cases with correct verdict/band | ↑ |
| **Critical-evidence recall** | % of expected critical facts found | ↑ |
| **Claim groundedness** | % claims that resolve to a real, quoted source | → 100% |
| **Hallucination rate** | % claims with no valid supporting evidence | → 0% |
| **Conflict handling** | % known conflicts surfaced (not hidden) | ↑ |
| **Insufficient-precision** | % of "Insufficient" verdicts that were correct to withhold | ↑ |
| **Cost/latency per run** | From the gateway | within target |

### A.5 Run metadata (provider-aware)
Every eval run **records**, so provider/model-version regressions are identifiable ([ADR-0016](adr/0016-gemini-mvp-provider.md)):
- **Model identifier + version** — the Gemini model used (e.g. `gemini-2.5-flash` / `gemini-2.5-pro`) and any API/model version string available.
- **Prompt / config version** — the versioned prompt + routing config used.
- **Run identifier** — the `run_id`.
- **Evaluation result** — metric outcomes for the run.
- **Token / usage metadata** — input+output tokens and estimated cost when available (from the gateway/cost boundary).

The **golden set stays provider-independent** (domain inputs + expected outputs). Because runs are tagged with the model id/version, a quality change after Google updates a Gemini model is attributable, and the golden set is re-run on any model/prompt change (a model-comparison run). This keeps "did the model regress?" separable from "did our logic regress?"

### A.6 Human review workflow
- A reviewer console lists sampled runs with the report, evidence, and trust panel.
- Reviewer grades: verdict correctness, groundedness, missed evidence, hidden conflicts, safety issues.
- Grades feed metrics; **hard/failed cases are promoted into the golden set** (the set compounds over time).
- (Beta+) high-impact runs can be gated behind human approval before delivery.

---

## Part B — Outcome Feedback Loop

### B.1 Why it's essential
Golden sets tell us if we match *expert opinion*; outcomes tell us if we match *reality*. Without outcomes, "confidence" can never be truly calibrated. This is the long-term data moat.

### B.2 What we collect (`outcome` table)
Lightweight, optional, non-blocking — captured in-app and via later follow-up:
- **Did you follow the recommendation?** (yes/no/partly)
- **What happened?** (bought / walked away / still deciding; and if bought, how it turned out)
- **Would you make the same decision again?** (yes/no)
- Free-text notes.

### B.3 How outcomes improve the system
```mermaid
flowchart LR
    RUN[Report Run + verdict/band] --> USER[User decision]
    USER --> OUT[Outcome captured over time]
    OUT --> ANALYZE[Analyze: band vs real result]
    ANALYZE --> CAL[Calibrate: does HIGH really mean high?]
    ANALYZE --> GOLD[Surprising misses -> golden set + prompt fixes]
    ANALYZE --> SRC[Re-weight source reliability]
    CAL --> RUBRIC[Tune Trust rubric thresholds]
```
- **Calibration:** compare each band against actual outcomes → adjust rubric thresholds; eventually justify a numeric score.
- **Golden set growth:** cases where we were confidently wrong become permanent regression tests.
- **Source reliability:** sources that repeatedly led to bad calls get down-weighted.
- **Product:** aggregate outcomes become social proof ("users who bought after a HIGH verdict reported X").

### B.4 Privacy
Outcomes are tenant-scoped, consent-based, and never expose one user's data to another. Aggregate/anonymized use only for cross-tenant learning ([08](08-safety-and-security.md)).

---
### Why / Alternatives / Trade-offs / Migration
- **Why first-class:** quality is the whole value prop; you can't improve what you don't measure.
- **Alternatives:** ad-hoc manual spot checks — rejected: not repeatable, no regression safety.
- **Trade-offs:** building golden sets is real, ongoing human effort — that effort *is* the moat.
- **Migration:** the eval harness and outcome data are exactly what a future ML-based calibrator/ranking model trains on — the lean choices here feed the platform later.
