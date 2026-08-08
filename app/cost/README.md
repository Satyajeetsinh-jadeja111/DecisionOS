# `app.cost`

**Cost Governance** ([09-cost-governance](../../docs-v2/09-cost-governance.md)):
per-run and per-tenant budgets, connector quotas, LLM routing policy, caching
strategy, and admission control — the controls that keep spend bounded.

**Boundary:** budget/routing enforced inside `llm_gateway`; admission control gates
run creation in `api` (§15.5).

**Status:** structural placeholder (M0.1). Implemented from **M3**.
