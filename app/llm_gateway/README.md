# `app.llm_gateway`

The **single choke point** for all LLM and tool calls (ADR-0009): provider routing,
retries/fallback, caching, budget enforcement ([09-cost-governance](../../docs-v2/09-cost-governance.md)),
prompt-injection sanitization + output validation ([08-safety-and-security](../../docs-v2/08-safety-and-security.md)),
and cost/token logging.

**Boundary:** the only package permitted to import provider SDKs; every other package
reaches models/tools through here (§15.5).

**Status:** structural placeholder (M0.1). Implemented from **M1.2**.
