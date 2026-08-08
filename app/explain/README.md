# `app.explain`

The **Explainability Layer** ([06-trust-and-explainability](../../docs-v2/06-trust-and-explainability.md)):
assembles the mandatory report sections — Recommendation, Why, Why-not, Evidence,
Conflicting evidence, Assumptions, Unknowns, Risks, Recommended next actions —
from claims + trust signals.

**Boundary:** enforces the **"no claim without evidence"** invariant in code, not as a
guideline; unresolved citations are dropped/flagged, never published
([16-coding-standards §16.5](../../docs-v2/16-coding-standards.md)).

**Status:** structural placeholder (M0.1). Implemented in **M2.2**.
