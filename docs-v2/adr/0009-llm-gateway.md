# ADR-0009 — A Single LLM/Tool Gateway Choke Point

- **Status:** Accepted · **Date:** 2026-08-07

## Context
Model and tool calls need consistent handling of provider routing, retries/fallback, caching, cost budgets, prompt-injection sanitization, output validation, tool-permission boundaries, and cost/token logging. Scattering these across the codebase guarantees inconsistency and safety holes.

## Decision
Route **all** model and tool access through a single **`llm_gateway`** package. Direct provider-SDK imports elsewhere are lint-blocked. The gateway is the enforcement point for [Safety](0015-row-level-security.md) (injection, egress, validation) and [Cost Governance](../09-cost-governance.md) (routing, budgets, caching).

## Alternatives
- **Call provider SDKs directly where needed:** less indirection. Rejected — no central place for safety/cost/routing; inconsistent, unauditable.
- **A heavy third-party LLM framework as the abstraction:** features out of the box. Rejected — lock-in and opacity around the exact safety/cost controls we consider core; we keep the gateway thin and owned.

## Consequences
- ✅ Model-agnostic (swap/route providers by config); one place for safety, budgets, caching, and cost/token telemetry; enables model comparison in the eval harness.
- ✅ Single, auditable untrusted-content and egress boundary.
- ⚠️ The gateway is a critical shared dependency → must be well-tested and not become a god-object (keep concerns as sub-modules).

## Future Migration
The gateway is where future defenses (classifier-based injection detection, per-tenant model routing) and new providers plug in without touching the pipeline ([04 §4.5](../04-ai-pipeline.md), [08](../08-safety-and-security.md), [17](../17-migration-path.md)).

> **Clarification (2026-08-08):** the MVP provider is the **Google Gemini API** (hosted, not local — [ADR-0016](0016-gemini-mvp-provider.md)). *Self-hosted models* are a **deferred future possibility** the gateway could support one day — explicitly **not** an MVP direction. This ADR's decision (single gateway, provider-agnostic) is unchanged and **not superseded**.
