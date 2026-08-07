# ADR-0011 — Property-Only MVP (No Multi-Domain, No SDK)

- **Status:** Accepted · **Date:** 2026-08-07 · **Supersedes:** V1 module SDK + marketplace

## Context
The long-term vision is multi-domain. But building the domain framework (SDK, registry, marketplace) before a second concrete domain exists produces the wrong abstraction and delays PMF. Trust and evaluation are only tractable when scope is narrow.

## Decision
Ship **only Property Intelligence** in the MVP, expressed as a **code-level `domain` config** (intake, checklist, connectors, report template, verdict space) — **not** a published SDK. Other packages read the config; none hardcode "property." A real SDK is extracted only after the **third** domain (rule of three).

## Alternatives
- **Multi-domain from day one (V1):** bigger TAM narrative. Rejected — unevaluable, slow, dilutes trust.
- **A generic "ask anything" assistant:** Rejected — no trust moat; competes with general chatbots.
- **Build the SDK now for "future speed":** Rejected — premature abstraction from a sample size of one.

## Consequences
- ✅ Focus → we can actually measure and win trust; faster to a shippable, trustworthy product.
- ✅ Domain-config seam keeps a second domain *additive*.
- ⚠️ Smaller initial market story; some rework when we generalize (accepted — the abstraction will be right).

## Future Migration
Second domain = a sibling domain config + its connectors (additive). SDK/marketplace arrive at the Platform phase, triggered by a demonstrated third domain and external authoring demand ([17](../17-migration-path.md)).
