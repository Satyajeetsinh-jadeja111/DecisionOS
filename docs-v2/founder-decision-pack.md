# Founder Decision Pack — DecisionOS

> **Single source of truth for product direction.** If a decision during implementation contradicts this document, this document wins until it is formally changed via the [change-management process](blueprint-freeze.md). Architecture baseline: **V2 Lean**. Date: 2026-08-07.

---

## 1. Vision
DecisionOS is an AI decision-intelligence product that answers one high-stakes question — *"Should I buy this property?"* — by researching trusted sources, verifying the evidence, reasoning across it, and returning a clear, explainable recommendation with its risks and a transparent confidence band. Unlike a chatbot (which guesses) or a listings site (which sells), DecisionOS shows its work: every claim is sourced, every risk is named, and when the evidence isn't good enough it says so instead of pretending. It is deliberately a **product first** and a platform later — the smallest system that could grow into "the AI OS for every important decision" once people demonstrably trust it.

## 2. Problem
A property purchase is a six- or seven-figure decision made on **fragmented, unverified, conflicted information**. The facts that matter — ownership/title, liens/encumbrances, zoning/legal use, hazard/flood exposure, fair valuation, local red flags — live across separate registries, maps, feeds, courts, and news. No individual checks them all; agents are conflicted; professional due diligence is slow and expensive. The result is avoidable, costly mistakes and decision anxiety.

**We are solving:** *"I'm about to make a huge property decision and I can't tell if it's a good idea, because I can't gather and trust the evidence myself."*

## 3. Target Customer

### First paying customer (who we build for)
**The serious individual property buyer / small investor** — someone about to spend a large sum on a specific property, motivated to de-risk it, and willing to pay for a fast, trustworthy, shareable second opinion. Secondary early signal: **buyer's agents/advisors** who want to look rigorous to clients.

### Who is NOT the target (explicitly)
- **Enterprises** (banks, insurers, large real-estate funds) — later roadmap; they need SSO, SLAs, integrations we deliberately defer.
- **Casual browsers / window-shoppers** — no willingness to pay; they use free listings sites.
- **Users of other decision domains** (business, agriculture, solar, etc.) — future, not now.
- **Developers wanting an API/platform** — no public API in the MVP.
- **Anyone seeking licensed legal or financial advice** — DecisionOS is decision *support*, not regulated advice.

> **Why this matters:** every "not-target" is a feature we don't build in the MVP. Focus is the strategy.

## 4. First Product

### Why Property Intelligence?
- **High stakes + high anxiety + willingness to pay** — the value of being right is enormous.
- **Bounded and evaluable** — a finite critical-evidence checklist means we can *measure* whether we're accurate (the whole trust bet depends on this).
- **Sourceable** — the critical facts have identifiable, largely authoritative sources.
- **Shareable output** — buyers share reports with partners/agents → built-in distribution.

### Why NOT multiple domains?
- Multiple domains multiply connectors, prompts, eval sets, and safety surfaces before we've proven **one** works — the classic platform-before-product trap.
- Trust and evaluation are only tractable when scope is narrow.
- The V2 architecture is **domain-config-ready** ([03-architecture](03-architecture.md), [17-migration-path](17-migration-path.md)), so a second domain later is an *additive* effort, not a rewrite. We earn breadth by first winning depth.

## 5. Success Metric

### North Star Metric: **Trusted Reports Delivered per Week**
> A "trusted report" = a completed report run that the user **viewed** and **rated the evidence credible/useful** (in-product signal), and that passed our automated groundedness checks.

**Why this one:**
- It is the **atomic unit of value** — a user getting a report they trust *is* the product working.
- It couples **volume with quality**: unlike "reports generated," it doesn't reward cranking out reports users don't trust; unlike "WAU," it isn't gamed by logins with no value delivered.
- It is a **leading indicator** of the things founders actually care about (retention, word-of-mouth, revenue) — trusted reports drive sharing and repeat use.
- It is **honest for a pre-revenue MVP**: we can move it before monetization is even on.

**Why not the alternatives:**
| Candidate | Why rejected as North Star |
|-----------|----------------------------|
| Reports generated | Rewards quantity over trust — dangerous for a trust product |
| Paid organizations | Lagging; too coarse pre-PMF; can't guide weekly iteration |
| Decision accuracy | Essential, but a **guardrail** (see below), not a growth metric; slow to measure (needs outcomes) |
| Weekly active users | Gameable; a user can be "active" without getting value |

**Guardrail metrics (must not regress while we grow the North Star):**
1. **Audited claim-error / hallucination rate → trending to 0** (existential).
2. **Cost per report within target** ([09-cost-governance](09-cost-governance.md)).
3. **Decision accuracy** (from the outcome loop, as data accrues — [07](07-evaluation-and-outcomes.md)).

## 6. MVP Definition

### Included (and nothing more)
- Auth + multi-tenant accounts (minimal RBAC).
- Guided **property intake** (address + key inputs).
- The **4-role pipeline** (Plan → Research via 5–8 connectors → Reason+Verify → Report).
- **Evidence** capture with source tier + freshness.
- **Trust Layer** — confidence bands + six trust signals.
- **Explainability Layer** — full report (Why / Why-not / Evidence / Conflicts / Assumptions / Unknowns / Risks / Next actions).
- **"Insufficient Evidence"** refusal behavior.
- **Evaluation subsystem** (golden sets, regression gate, hallucination tracking, human review) — first-class.
- **AI Safety** (injection/PII/egress) + **Cost Governance** (budgets/quotas/caching) — first-class.
- Shareable report link + PDF export.
- **Outcome feedback** capture.
- Billing + usage limits (Stripe).
- Basic admin/quality dashboards.

### Excluded (→ moved to Roadmap [14](14-roadmap.md) / [17](17-migration-path.md))
| Excluded | Goes to |
|----------|---------|
| Any second domain, module SDK, marketplace | Platform phase |
| Graph database, cross-decision graph insights | Platform phase (trigger: measured traversal need) |
| Specialized runtime agents | Platform phase (trigger: eval-proven need) |
| Numeric calibrated confidence score | Beta (trigger: outcome data) |
| Advanced simulation / what-if | Beta+ |
| Public API + partner integrations | Beta |
| SSO/SAML, fine-grained RBAC, VPC, SLA | Enterprise |
| Kubernetes / multi-region | Enterprise |
| Real-time collaboration, native mobile apps | Post-PMF |
| Maps view | MVP-stretch (P2), else Beta |

## 7. Product Principles
The tie-breakers for every judgment call during build. When two are in tension, the higher one wins.

1. **Evidence over opinions** — no claim ships without a source.
2. **Trust over speed** — a slower, correct, "I don't know" beats a fast, confident guess.
3. **Explainability over complexity** — if we can't explain *why*, we don't show it.
4. **Safety over automation** — never take an action or assert a fact we can't defend; treat all fetched content as hostile.
5. **Evaluation over intuition** — quality is measured, not asserted; regressions block releases.
6. **Simple before scalable** — build the smallest thing that works; defer scale until it's a real, measured problem.
7. **Product before platform** — earn the platform by winning one product.

---
### Why / Alternatives / Trade-offs / Migration
- **Why fix this now:** ambiguity in direction is more expensive than ambiguity in code; this pack removes it before engineers start.
- **Alternatives considered:** keep scope open "to stay flexible" — rejected: flexibility pre-PMF is how startups dilute focus and ship nothing trustworthy.
- **Trade-offs:** we say no to a lot of appealing scope and a bigger initial TAM narrative.
- **Future migration:** the excluded list is a *deferral ledger* with triggers ([17](17-migration-path.md)); nothing here forecloses the platform vision.
