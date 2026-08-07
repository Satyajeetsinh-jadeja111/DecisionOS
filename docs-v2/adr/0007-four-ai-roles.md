# ADR-0007 — Four AI Roles Instead of a Multi-Agent System

- **Status:** Accepted · **Date:** 2026-08-07 · **Supersedes:** the V1 14-agent design

## Context
V1 specified 14 orchestrated agents. Most were really *tools + prompts*, not autonomous agents. Each agent is a prompt surface to evaluate, secure against injection, budget, and debug. For a small team building a *trust* product, that is a large, risky surface with little early payoff.

## Decision
Implement the AI pipeline as **four logical roles**, executed as a linear pipeline in the `worker`: **1) Planner, 2) Research (tools), 3) Reasoning + Verification, 4) Report Generator.** Roles are typed functions over shared state behind the [LLM Gateway](0009-llm-gateway.md) — not separate runtime services.

## Alternatives
- **14 autonomous agents (V1):** specialist purity, parallel autonomy. Rejected — complexity, cost, and a huge safety/eval surface with no early benefit.
- **Single mega-prompt ("do everything"):** simplest. Rejected — unverifiable, uncontrollable, unsafe; can't enforce evidence-linking or deterministic gating.

## Consequences
- ✅ ~4 prompt surfaces to eval/harden instead of 14; one centralized untrusted-content boundary (the extract step); determinism where it matters (checklist, verdict gating, band computation are code).
- ✅ Parallelism preserved via tool-call fan-out inside Research.
- ⚠️ Less specialist purity; genuinely hard cases may later need a dedicated verifier or domain agent.

## Future Migration
Because roles are functions behind the gateway, promoting a role (e.g. Verification) or a checklist item into a **dedicated agent** is additive — done only where the eval harness proves the single loop insufficient ([04](../04-ai-pipeline.md), [17](../17-migration-path.md)).
