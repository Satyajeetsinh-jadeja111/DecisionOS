# `app.pipeline`

The four-role AI pipeline (ADR-0007, [04-ai-pipeline](../../docs-v2/04-ai-pipeline.md)):
**Planner → Research (tools) → Reasoning + Verification → Report Generator**. Runs in
the worker as typed functions over run state — not separate services.

**Boundary:** may depend on `domain`, `llm_gateway`, `connectors`, `trust`, `explain`,
`store` — never the reverse (§15.5, enforced by import-linter).

**Status:** structural placeholder (M0.1). Implemented from **M1.2**.
