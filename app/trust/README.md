# `app.trust`

The **Trust Layer** (ADR-0010, [06-trust-and-explainability](../../docs-v2/06-trust-and-explainability.md)):
the deterministic rubric that computes the confidence **band**
(High / Medium / Low / Insufficient) and the six trust signals (source quality,
corroboration, freshness, completeness, uncertainty, conflicts).

**Boundary:** the band is computed here from the evidence coverage map — **never**
chosen by a model ([16-coding-standards §16.5](../../docs-v2/16-coding-standards.md)).

**Status:** structural placeholder (M0.1). Implemented in **M2.1**.
