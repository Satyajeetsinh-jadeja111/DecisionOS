# `app.connectors`

The 5–8 property data-source adapters plus the fair-share scheduler (ADR-0008,
[10-connectors](../../docs-v2/10-connectors.md)). Each connector implements the uniform
interface: `search` / `fetch` / `capabilities` / `license` / `rate_limits` / `health`,
with retries, caching, and health monitoring.

**Boundary:** connectors are invoked only via the gateway/scheduler (for budgets +
sanitization); fetched content is treated as untrusted data (§15.5, [08](../../docs-v2/08-safety-and-security.md)).

**Status:** structural placeholder (M0.1). Implemented from **M1.2**.
