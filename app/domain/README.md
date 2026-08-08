# `app.domain`

The Property **domain configuration** — the single place "property" logic lives:
intake schema, research checklist (what must be covered), report template, and the
verdict space (ADR-0011, [04-ai-pipeline](../../docs-v2/04-ai-pipeline.md)).

**Boundary:** no other package hardcodes property specifics — they read this config,
so adding a domain later is a sibling config, not edits everywhere (§15.5).

**Status:** structural placeholder (M0.1). Implemented in **M1.1**.
