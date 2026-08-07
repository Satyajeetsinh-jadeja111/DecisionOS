# ADR-0010 — Qualitative Confidence Bands (Not a Numeric Score)

- **Status:** Accepted · **Date:** 2026-08-07 · **Supersedes:** V1 numeric 0–100 confidence

## Context
A precise number (e.g. "72%") implies a **calibration we cannot yet justify** — we have no outcome data at launch, and an LLM-chosen number is arbitrary and gameable. For a trust product, confidently-wrong precision is the worst failure mode.

## Decision
Express confidence as **four bands — High / Medium / Low / Insufficient Evidence** — computed by a **deterministic rubric** in the `trust` package (not chosen by a model), from per-critical-item coverage, corroboration, source tier, freshness, and conflicts. **Insufficient Evidence withholds the verdict entirely.** ([06](../06-trust-and-explainability.md))

## Alternatives
- **Numeric score from the model (V1):** looks precise. Rejected — false precision, uncalibrated, gameable.
- **Numeric score from a formula:** deterministic but still implies unearned precision and needs weight tuning without data.
- **No confidence at all:** Rejected — trust requires signaling certainty.

## Consequences
- ✅ Honest, explainable, testable; the model can't inflate confidence; "I don't know" is a first-class outcome (the trust moat).
- ⚠️ Coarser than a number; some users want a single figure → deferred, not denied.

## Future Migration
The rubric already emits **per-item scores**; combined with the [outcome loop](../07-evaluation-and-outcomes.md) these are the exact training signal for a **calibrated numeric score** later — introduced only once outcome data supports it, with bands remaining the default UI ([17](../17-migration-path.md)).
