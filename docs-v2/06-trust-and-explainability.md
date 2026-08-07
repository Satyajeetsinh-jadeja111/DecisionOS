# 6 — Trust & Explainability Layers (V2 Lean)

> These two layers **are the product.** A verdict without trust and explanation is just a chatbot guess. Both are deterministic, code-owned layers — the LLM never decides the confidence band, and never emits an unexplained claim.

---

## Part A — Trust Layer

### A.1 Purpose
Turn a pile of evidence into an honest assessment of **how much we should believe the verdict**, expressed as a **confidence band** plus visible **trust signals**.

### A.2 The six trust signals (per run)
| Signal | Question | How it's measured |
|--------|----------|-------------------|
| **Source quality** | Are the facts from authoritative sources? | Highest tier among sources per critical item (see tiers below) |
| **Corroboration** | Do independent sources agree? | Count of independent sources per critical claim |
| **Freshness** | Is the data current? | `observed_at` vs per-item freshness threshold (fresh / aging / stale) |
| **Completeness** | Are all critical checklist items covered? | Covered critical items ÷ total critical items |
| **Uncertainty** | How sure was extraction/reasoning? | Extraction certainty + single-source flags |
| **Conflicts** | Is there contradicting evidence? | Count + severity (blocking vs non-blocking) of unresolved conflicts |

### A.3 Source tiers
| Tier | Examples | Weight |
|------|----------|--------|
| **T1 Primary/official** | Government registry, court records, official hazard maps | Highest |
| **T2 Verified commercial** | Licensed data providers, reputable valuation feeds | High |
| **T3 Secondary** | Established news, aggregators | Medium |
| **T4 Unverified** | Listings copy, forums, single blog | Low (corroboration required) |

### A.4 Confidence bands — exact determination
The band is computed by a **deterministic rubric** over the signals. Each critical checklist item (e.g. *ownership/title*, *encumbrances/liens*, *zoning/legal use*, *hazard/flood*, *valuation*) is scored, then the run band is the rubric result:

```
Per critical item status:
  STRONG  = covered by >=2 independent sources incl. >=1 T1/T2, fresh, no unresolved conflict
  WEAK    = covered by exactly 1 credible source, OR aging data, OR only T3/T4 corroborated
  MISSING = no credible evidence, OR unresolved BLOCKING conflict

Run band:
  HIGH         = ALL critical items STRONG,             and no blocking conflicts
  MEDIUM       = all critical items at least WEAK,       minor/non-blocking conflicts only
  LOW          = at least one critical item WEAK-only    and none MISSING, OR stale key data
  INSUFFICIENT = any critical item MISSING               (=> verdict is withheld)
```

**Key rule:** `INSUFFICIENT` is not a low score — it **blocks a recommendation entirely.** The verdict becomes *"Insufficient evidence to decide"* and the report explains exactly which critical item is missing and why. *We would rather say "we don't know" than be confidently wrong* — this is the trust moat.

### A.5 Verdict × band matrix (Property)
| Verdict | Allowed bands | Meaning |
|---------|---------------|---------|
| **Buy** | High, Medium | Evidence supports; risks understood |
| **Buy with caution** | Medium, Low | Supports but with notable risks/gaps |
| **Do not buy** | High, Medium, Low | Evidence shows disqualifying risk |
| **Insufficient evidence to decide** | Insufficient | Critical item unverifiable → no verdict |

### A.6 Surfacing to the user
- A **band chip** next to the verdict (color + icon + label — never color alone) with a one-line reason ("2 of 5 critical items rely on a single source").
- A **Trust panel** showing the six signals as simple meters/labels.
- Per-claim: the source tier badge, freshness, and corroboration count are always visible in the Evidence view ([12](12-frontend.md)).

---

## Part B — Explainability Layer

### B.1 Purpose
Guarantee every report answers the questions a careful advisor would. Explainability is assembled by the `explain` package from **claims + trust**, not free-written by the model.

### B.2 Required report sections (all mandatory)
| Section | Must contain |
|---------|--------------|
| **Recommendation** | Verdict + confidence band + one-line reason |
| **Why** | The strongest supporting claims, each cited |
| **Why not** | The strongest opposing/cautionary claims, each cited |
| **Evidence** | The sourced facts, with tier + freshness + link to snapshot |
| **Conflicting evidence** | Contradictions shown side-by-side with sources |
| **Assumptions** | What the analysis assumed (e.g. "intended as primary residence") |
| **Unknowns** | Checklist items not fully covered + why they matter |
| **Risks** | Enumerated risks with severity + supporting evidence |
| **Recommended next actions** | Concrete steps (e.g. "commission a survey", "verify lien X with county") |

### B.3 Rules
- **No unbacked claim:** every factual sentence resolves to ≥1 evidence ID; unresolved → dropped/flagged.
- **Symmetry:** "Why not" and "Unknowns" are never empty by omission — if truly none, the report says so explicitly.
- **Traceability:** clicking any claim reveals its supporting *and* contradicting evidence.
- **Honesty on gaps:** unknowns and missing sources are first-class content, not footnotes.

### B.4 Example (abridged)
```
Recommendation: Buy with caution — MEDIUM confidence
  (valuation and hazard are strong; one lien is single-sourced)

Why:
  - Clear registered ownership, no ownership disputes. [E-4, County Registry, T1, fresh]
  - Valuation in line with 6 comparables. [E-11..E-16, Valuation feed, T2]
Why not:
  - Possible active lien (~$18ك). [E-22, Court records, T1] — but single source; see Conflicts.
Conflicting evidence:
  - E-22 (lien present) vs E-23 (title report shows none). Unresolved → risk flagged.
Assumptions: primary-residence use; standard financing.
Unknowns: flood re-zoning pending (E-30 aging). Recommend verifying current map.
Risks: [High] unresolved lien; [Med] flood re-zoning uncertainty.
Next actions: 1) Confirm lien status with county. 2) Pull latest flood map. 3) Title insurance.
```

---
### Why / Alternatives / Trade-offs / Migration
- **Why deterministic bands:** honesty + testability; the model can't inflate confidence.
- **Alternatives:** numeric score from the model (V1) — rejected: false precision, uncalibrated, gameable.
- **Trade-offs:** bands are coarser than a number; some users want a single figure — we add a calibrated number **only after** outcome data supports it ([07](07-evaluation-and-outcomes.md), [17](17-migration-path.md)).
- **Migration:** the rubric's per-item scores are exactly the training signal for a future calibrated model — nothing is thrown away.
