# 1 — Vision & Product (V2 Lean)

## Mission
Give anyone the rigor of professional due diligence for a high-stakes decision — instantly, transparently, and affordably.

## Long-term vision (unchanged)
The AI operating system for every important decision, across many domains. **What changed is the path, not the destination:** we earn the platform by first winning a single product.

## V2 product scope — the one question
> **"Should I buy this property?"**

Everything in V2 exists to answer that one question better than any alternative. We do not build for other decisions yet; we build so other decisions become *possible later* (see [17-migration-path](17-migration-path.md)).

For a given property, DecisionOS will:
- **Research** it across 5–8 trusted sources.
- **Gather evidence** (title/ownership, encumbrances, zoning, hazards/flood, comparables/valuation signals, local context, notable news/legal events).
- **Verify** via corroboration and source tiering.
- **Explain reasoning** — Why / Why not / Assumptions / Unknowns.
- **Highlight risks** explicitly.
- **Recommend an action** with a confidence band.
- **Generate a professional report** the user can share.

## Problem statement (focused)
People make six- and seven-figure property decisions on fragmented, unverified information: facts live across registries, hazard maps, listings, courts, and news; nobody checks them all; agents are conflicted; professional diligence is slow and expensive. The result is avoidable, expensive mistakes.

## Why lean, why now
- Frontier models can plan and use tools well enough for a *bounded* domain.
- A narrow domain makes **evaluation tractable** — we can actually measure if we're right.
- A small, trustworthy product beats a broad, unproven platform for winning early users.

## Target users (V2)
| Persona | JTBD | What wins them |
|---------|------|----------------|
| **First-time / individual buyer** | "Is this specific property a safe buy?" | Plain-English verdict + evidence + risks they'd never have found |
| **Small investor / landlord** | "Quick, repeatable diligence on candidates" | Fast, consistent reports; shareable |
| **Buyer's agent / advisor (early B2B signal)** | "Impress clients, save research time" | Professional report with their client |

Enterprise is **future roadmap**, not a V2 target — but we keep the door open (multi-tenant from day one).

## Competitive positioning
*For a property buyer who needs to trust a big decision, DecisionOS researches the sources that matter, verifies them, and explains a clear recommendation with its risks — unlike listings sites (which sell), chatbots (which guess), and consultants (which cost a fortune).*

## USP (V2)
1. **Evidence-first** — every claim is sourced.
2. **Explainable** — Why, Why-not, conflicts, unknowns, risks, next actions.
3. **Trust-scored** — transparent confidence bands, not a fake number.
4. **Continuously evaluated** — quality is measured, not assumed.
5. **Safe** — designed against prompt injection and PII leakage.

## Business model (lean)
Self-serve, product-led. Monetize per-decision value.

| Stream | V2 | Later |
|--------|----|-------|
| Subscription | Free trial → paid tiers | Team/Enterprise |
| Usage credits | Deep report credits | Volume/API |
| API | — (not in V2) | Beta+ |

## Pricing hypothesis (validate, don't defend)
| Tier | Indicative | For | Limits |
|------|-----------|-----|--------|
| Free | $0 | Try one report | 1–2 reports, shallow |
| Pro | ~$29/mo | Individuals | ~20 reports/mo, deep, shareable |
| Later: Team | — | Agents/advisors | Collaboration, branding |

## Go-to-market (lean)
1. **SEO/content** around "should I buy [X] / property red flags / due diligence checklist."
2. **A free single report** as the activation hook.
3. **Shareable reports** = built-in distribution (buyers share with partners/agents).
4. Manual outreach to buyer's agents for early B2B signal.

## What success looks like (PMF signals)
- Users complete a report **and** say the evidence is credible/useful.
- Repeat usage (multiple properties per user).
- Organic sharing of reports.
- **Measured** low hallucination/error rate on audited claims (see [07](07-evaluation-and-outcomes.md)).

## North-star & guardrails
- **North star:** trusted reports delivered (viewed + rated credible).
- **Guardrail #1 (existential):** audited claim-error rate → trending to zero.
- **Guardrail #2:** cost per report within target (see [09](09-cost-governance.md)).

---
### Why / Alternatives / Trade-offs / Migration
- **Why one question:** focus makes trust and evaluation achievable; breadth dilutes both.
- **Alternatives considered:** (a) multi-domain from day one — rejected: unevaluable, slow; (b) generic "ask anything" assistant — rejected: no trust moat, competes with ChatGPT.
- **Trade-offs:** smaller initial TAM narrative; slower to look like a "platform."
- **Migration path:** the product's internals are domain-configurable (see [03](03-architecture.md) & [17](17-migration-path.md)), so a second domain is an additive config + connectors effort, not a rewrite.
