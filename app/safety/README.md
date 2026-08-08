# `app.safety`

The **AI Safety subsystem** ([08-safety-and-security](../../docs-v2/08-safety-and-security.md)):
prompt-injection defense, content sanitization, PII detection/redaction,
tool-permission boundaries, output validation, and the SSRF/egress guard.

**Boundary:** enforced at the `llm_gateway` boundary; all fetched/external content
passes through here as untrusted data before use (§15.5).

**Status:** structural placeholder (M0.1). Implemented from **M3** (safety hardening
lands alongside the pipeline that needs it).
