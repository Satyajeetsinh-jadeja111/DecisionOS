# `app.domain`

The Property **domain configuration** — the single place "property" logic lives:
intake schema, research checklist (what must be covered), report template, and the
verdict space (ADR-0011, [04-ai-pipeline](../../docs-v2/04-ai-pipeline.md)).

**Boundary:** no other package hardcodes property specifics — they read this config,
so adding a domain later is a sibling config, not edits everywhere (§15.5).

**Status:** ✅ implemented in **M1.1** — `property.py` (`PropertyIntake` + checklist +
verdict space + report sections), `base.py` (`DomainConfig`), and a `get_domain(key)`
registry (ADR-0018). `validate_inputs` is used by decision creation; the checklist /
verdicts are consumed by the pipeline (M1.2) and Trust layer (M2).
