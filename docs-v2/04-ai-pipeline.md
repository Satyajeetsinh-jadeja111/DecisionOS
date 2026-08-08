# 4 — AI Pipeline (V2 Lean)

## 4.1 From 14 agents to 4 roles
V2 replaces the multi-agent system with **four logical roles**, executed as a linear pipeline in the `worker`. They are functions over typed state — **not** separate runtime services. Specialist knowledge (legal, hazard, valuation, etc.) lives as **tools/connectors and prompt configuration**, not as autonomous agents.

```mermaid
flowchart LR
    IN[Decision inputs + domain checklist] --> P[1. PLANNER]
    P --> R[2. RESEARCH - tool/connector calls]
    R --> V[3. REASONING + VERIFICATION]
    V --> T[Trust Layer: band + signals]
    T --> G[4. REPORT GENERATOR - Explainability]
    G --> OUT[Explainable report + verdict + band]
    V -. gaps: one bounded re-research .-> R
```

## 4.2 The four roles

### 1) Planner
- **Input:** decision inputs (address, budget, intent) + the Property **research checklist** from `domain`.
- **Output:** a concrete research plan = the checklist instantiated for this property (what to look up, which connectors, what "critical" means).
- **Prompt strategy:** deterministic scaffold + LLM only to tailor/prioritize; output is validated JSON. The checklist is code-owned, so the plan can't silently omit a critical item.
- **Failure recovery:** invalid output → repair pass → fall back to the default checklist (never skip critical items).

### 2) Research (tools, not agents)
- **Input:** the plan.
- **Behavior:** calls **connectors as tools** (title/ownership, encumbrances, zoning, hazard/flood, comparables/valuation, local context, news/legal). Runs independent lookups **in parallel** (async gather with per-tool timeouts).
- **Output:** a set of **Evidence** records (statement, value, source, tier, freshness, snapshot ref, extraction certainty).
- **Prompt strategy:** *retrieve-then-extract* — the connector fetches (deterministic); a cheap model extracts structured facts and must quote the supporting source span (grounding to reduce fabrication).
- **Failure recovery:** per-tool retry+backoff; hard failure → a `source_unavailable` evidence marker (never silent) → reflected in Trust.

### 3) Reasoning + Verification
- **Input:** evidence set + checklist.
- **Behavior (single role, both jobs):**
  - **Verify:** corroborate across sources; tag single-source/stale/low-tier facts; group conflicts.
  - **Reason:** turn verified evidence into **claims** (each linked to supporting + contradicting evidence) and a candidate verdict with an explicit rationale.
- **Output:** claims, conflicts, candidate verdict, coverage map (which checklist items are satisfied).
- **Prompt strategy:** structured reasoning kept internal; only the *evidence-linked justification* is surfaced. Enforces **no claim without evidence**.
- **Failure recovery:** if critical checklist items are unmet → request **one** bounded re-research pass; if still unmet → verdict = **Insufficient Evidence** (no forced recommendation).

> The Trust Layer ([06](06-trust-and-explainability.md)) then computes the confidence **band** from the coverage map, corroboration, freshness, and conflicts — deterministically, not by asking the model.

### 4) Report Generator (Explainability)
- **Input:** claims, verdict, band, trust signals, report template.
- **Output:** the explainable report with all required sections (Why / Why-not / Evidence / Conflicting evidence / Assumptions / Unknowns / Risks / Recommended next actions).
- **Prompt strategy:** template-constrained; every factual sentence carries a citation token resolving to evidence IDs. Unresolvable citation → sentence dropped/marked, **never published unbacked**.
- **Failure recovery:** if generation fails validation, retry once; else return a structured report from claims without prose flourish (degrade, don't fabricate).

## 4.3 Why this is enough (and safer)
- **Fewer prompt surfaces** (≈4 vs 14) → each is eval-covered and injection-hardened.
- **One untrusted-content boundary** (the Research extract step), centralized in the gateway.
- **Parallelism preserved** — it's in the tool-call fan-out, not in orchestrating services.
- **Determinism where it matters** — checklist, verdict-gating, and band computation are code, not model whim.

## 4.4 Context handling (cost-aware)
Each role receives only what it needs: Planner gets inputs+checklist; Research gets one plan item at a time; Reasoning gets the evidence set (chunked/summarized by a cheap model if large); Report gets claims+trust. No role gets the full transcript. Token usage is logged per role per run ([09](09-cost-governance.md)).

## 4.5 The LLM/Tool Gateway (single choke point)
Every model and tool call goes through `llm_gateway`, which provides: provider routing (strong vs cheap model), retries + fallback, prompt/response **caching**, **budget enforcement** (stop before overspend), **prompt-injection sanitization** of tool inputs/outputs, **output schema validation**, tool-permission boundaries, and cost/token logging. This is what makes the pipeline model-agnostic, safe, and affordable at once.

> **MVP provider:** the concrete provider behind the gateway is the **Google Gemini API** — a hosted external service, not local AI ([ADR-0016](adr/0016-gemini-mvp-provider.md)): Gemini Pro for reasoning/report, Gemini Flash for extraction. The *principle* stays provider-agnostic — only `llm_gateway` may import the Gemini SDK, and another provider can be added later as an additional adapter without pipeline changes. The Gemini adapter is implemented in M1.2.

## 4.6 Failure recovery summary
| Failure | Handling |
|---------|----------|
| Connector timeout/error | Retry+backoff → `source_unavailable` marker → Trust penalty |
| LLM error/timeout | Gateway fallback model → retry → honest partial |
| Invalid structured output | Schema repair pass → safe default |
| Critical coverage unmet | One bounded re-research → else Insufficient Evidence |
| Budget exceeded | Stop gracefully, publish partial, flag |
| Worker crash | Reaper requeues from last checkpoint (idempotent stages) |

---
### Why / Alternatives / Trade-offs / Migration
- **Why 4 roles:** matches the actual cognitive steps; minimizes surfaces to secure and evaluate.
- **Alternatives:** (a) 14 agents (V1) — rejected: complexity/cost with no early payoff; (b) a single mega-prompt — rejected: unverifiable, uncontrollable, unsafe.
- **Trade-offs:** less "specialist purity"; harder cases may later need a dedicated verifier or domain agent.
- **Migration:** because roles are typed functions behind the gateway, promoting Research or Verification into specialized agents later is additive — introduce them only where evals prove the single loop insufficient ([17](17-migration-path.md)).
