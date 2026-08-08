# `app.llm_gateway`

The **single choke point** for all LLM and tool calls (ADR-0009): provider routing,
retries/fallback, caching, budget enforcement ([09-cost-governance](../../docs-v2/09-cost-governance.md)),
prompt-injection sanitization + output validation ([08-safety-and-security](../../docs-v2/08-safety-and-security.md)),
and cost/token logging.

**Boundary:** the only package permitted to import provider SDKs; every other package
reaches models/tools through here (§15.5).

**MVP provider — Google Gemini API (ADR-0016):** Gemini is the concrete MVP provider,
a **hosted external API (not local AI)**. Its adapter/client will live *inside* this
package (e.g. `providers/gemini.py`) behind a **generic provider interface** — the rest
of DecisionOS never imports the Gemini SDK. We are not building multi-provider support
now, but the interface stays generic so another provider can be added later.
Configuration: `DECISIONOS_LLM_PROVIDER`, `DECISIONOS_GEMINI_API_KEY` (secret,
server-side only), `DECISIONOS_GEMINI_MODEL`, `DECISIONOS_GEMINI_MODEL_REASONING`.

**Status:** structural placeholder (M0.1). Provider config names exist now; the Gemini
adapter, SDK dependency, and API calls are implemented in **M1.2** (an import-linter
contract will then forbid `google`-genai SDK imports outside this package).
