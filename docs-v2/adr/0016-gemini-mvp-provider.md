# ADR-0016 — Google Gemini API as the MVP LLM Provider (behind the Gateway)

- **Status:** Accepted · **Date:** 2026-08-08 · **Resolves:** OQ-2 (LLM provider) · **Complements:** [ADR-0009](0009-llm-gateway.md)

## Context
The V2 blueprint deliberately left the concrete LLM provider open ([OQ-2](../blueprint-freeze.md)) while mandating that **all** model/tool access flow through a single boundary, `app/llm_gateway/` ([ADR-0009](0009-llm-gateway.md), [§15.5](../15-folder-structure.md)). Several documents also mentioned a "self-hosted/cheaper model" as a possible PII mitigation, which implied local AI. A clarified product decision now selects the provider and rules local AI out for the MVP.

## Decision
- **Google Gemini API is the MVP LLM provider.** It is a **hosted external API — NOT local AI.**
- **`app/llm_gateway/` remains the only provider boundary.** The Gemini adapter/client will live inside the gateway (e.g. `app/llm_gateway/providers/gemini.py`); the rest of DecisionOS never imports the Gemini SDK.
- **The architecture stays provider-agnostic internally.** The gateway exposes a generic provider interface; Gemini is one concrete implementation.
- **We are NOT building multi-provider support now.** The interface stays generic enough to add a provider later, but only Gemini is wired.
- **No local AI.** We are **not** using Ollama, vLLM, llama.cpp, Transformers, local/self-hosted models, GPU inference, or any model-serving runtime.
- **Implementation is deferred to M1.2.** M0.1 (done) and M0.2 (auth/tenancy) contain **no** Gemini code or calls. This ADR + the accompanying config *names* are the only present footprint; the SDK is not installed and no API calls are made.
- **PII handling changes:** the "keep PII in-boundary via a self-hosted model" option is removed. The MVP approach is **PII minimization + redaction before any Gemini call**, plus provider data-retention/DPA controls ([08-safety-and-security](../08-safety-and-security.md)).

## Model selection
Model IDs are **configurable settings**, not hard-coded behavior. Recommended MVP defaults (to be confirmed against Google's current Gemini API model list at M1.2):
- `DECISIONOS_GEMINI_MODEL=gemini-2.5-flash` — default, cost-efficient (extraction/classification/summarization).
- `DECISIONOS_GEMINI_MODEL_REASONING=gemini-2.5-pro` — reasoning-heavy steps (reasoning/verification, report).

## Configuration (names only in this phase)
`DECISIONOS_LLM_PROVIDER=gemini` · `DECISIONOS_GEMINI_API_KEY` (secret, blank in the repo, from env/secret store, server-side only, never logged, never exposed to `apps/web`) · `DECISIONOS_GEMINI_MODEL` · `DECISIONOS_GEMINI_MODEL_REASONING`.

## Mandatory security considerations (external provider)
- **Data leaves our boundary:** minimize/redact PII and sensitive property data before the gateway call; send only what a step needs.
- **Retention/DPA:** use the Gemini **API** tier with no-training / appropriate-retention terms and a DPA (distinct from consumer Gemini).
- **Prompt injection / untrusted content:** unchanged — fetched content is sanitized and wrapped as data, never instructions.
- **Tool-call isolation:** if Gemini function-calling is used, tool args are schema-validated and tools are allow-listed by the gateway.
- **Egress:** the Gemini API endpoint is added to the egress allow-list; no other egress from the model path.
- **API-key protection:** secret-store only; never in the repo, logs, or the web bundle.

## Alternatives
- **Local/self-hosted model (Ollama/vLLM/etc.):** would keep PII in-boundary but adds GPU/serving ops cost and is out of scope for a lean MVP — **rejected** (explicitly, per product decision).
- **Multi-provider abstraction now:** premature; the generic interface preserves the option — **deferred**.
- **A different hosted provider (OpenAI/Anthropic/etc.):** viable behind the same gateway; not the chosen MVP provider — **deferred**.

## Consequences
- ✅ One concrete provider to build, evaluate, and secure; gateway keeps it swappable later.
- ✅ ADR-0009 remains valid and is **not superseded**; this ADR names the MVP provider it routes to.
- ⚠️ All model traffic is external → PII redaction + retention/DPA + egress controls are load-bearing (see [08](../08-safety-and-security.md)).
- ⚠️ Cost is per-token per Gemini model → the `cost` boundary must meter Gemini usage ([09](../09-cost-governance.md)).
- ⚠️ Eval must record the Gemini model id/version so provider-version regressions are identifiable ([07](../07-evaluation-and-outcomes.md)).

## Future Migration
Adding a second provider later = another adapter behind the same interface + config routing, with no pipeline changes. Self-hosted models remain a *deferred future possibility* the gateway could support — explicitly **not** an MVP direction ([17-migration-path](../17-migration-path.md)).
