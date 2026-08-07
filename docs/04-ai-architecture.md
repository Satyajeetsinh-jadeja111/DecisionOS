# 4 — AI Architecture (Multi-Agent System)

## 4.1 Design Goals
- **Verifiable, not fluent.** Every output traces to evidence.
- **Parallel & resilient.** Independent research runs concurrently; one failing source never fails the run.
- **Bounded & auditable.** Token/cost caps, timeouts, and full traces per agent.
- **Model-agnostic.** All calls go through the **LLM/Tool Gateway**.
- **Deterministic seams.** Orchestration logic is code; only reasoning/extraction is LLM.

## 4.2 Agent Topology

```mermaid
flowchart TB
    ORCH[Orchestrator - code, durable] --> PLAN[Planner Agent]
    PLAN --> DISPATCH{Fan-out research plan}

    DISPATCH --> LEGAL[Legal Agent]
    DISPATCH --> WEATHER[Weather Agent]
    DISPATCH --> MAPS[Maps Agent]
    DISPATCH --> SAT[Satellite Agent]
    DISPATCH --> FIN[Finance Agent]
    DISPATCH --> NEWS[News Agent]
    DISPATCH --> COURT[Court Agent]

    LEGAL --> FC[Fact Checker]
    WEATHER --> FC
    MAPS --> FC
    SAT --> FC
    FIN --> FC
    NEWS --> FC
    COURT --> FC

    FC --> REASON[Reasoning Agent]
    REASON --> REVIEW[Reviewer Agent]
    REVIEW -->|gaps found| PLAN
    REVIEW -->|ok| WRITER[Report Writer]
    WRITER --> MEM[Memory Agent]
    SIM[Simulation Agent] -.what-if.-> REASON
    MEM -.reuse.-> PLAN
```

## 4.3 Agent Specifications

> Common contract for every agent: **Input** (typed task + context slice), **Output** (typed, evidence-linked), **Tools** (via gateway), **Prompt strategy**, **Failure recovery**, **Budget** (tokens, time, $).

### Planner Agent
- **Input:** decision inputs, module spec, prior memory hits.
- **Output:** a research plan = DAG of tasks with source targets, priorities, and stop conditions.
- **Prompt strategy:** decomposition prompt + module-provided checklist; forced to output structured JSON (task graph). Few-shot with domain exemplars.
- **Failure recovery:** if plan invalid JSON → repair pass; if under-specified → default module checklist.
- **Notes:** Planner does no research itself; it only plans and later re-plans on Reviewer feedback.

### Research Agents (Legal, Weather, Maps, Satellite, Finance, News, Court, …)
Specialists sharing a base `ResearchAgent`:
| Agent | Sources (examples) | Extracts |
|-------|--------------------|----------|
| **Legal** | title/registry, zoning, liens, regulations | ownership, encumbrances, restrictions |
| **Weather** | climate/weather APIs | flood/climate risk, seasonality |
| **Maps** | geocoding, POIs, routing | location context, proximity, accessibility |
| **Satellite** | imagery providers | land use, structures, change detection |
| **Finance** | market/financial data, filings | valuation, comparables, financial health |
| **News** | news APIs, press | reputation, recent events, sentiment |
| **Court** | court/case records | litigation, judgments, disputes |

- **Input:** task from plan + entity refs + source config.
- **Output:** list of **Evidence** (fact, source, url, timestamp, raw snapshot ref, confidence, license).
- **Prompt strategy:** retrieval-then-extract. Fetch via connector (deterministic); LLM only structures/extracts with strict schema and "quote the source span" requirement to reduce fabrication.
- **Failure recovery:** per-source retry with backoff; on hard failure emit `source_unavailable` evidence (not silent); Orchestrator adjusts confidence.
- **Context handling:** each agent gets only its task slice (context isolation) → prevents context bloat and cross-source contamination.

### Fact Checker
- **Input:** candidate evidence set.
- **Output:** verified/flagged evidence with a verification note and adjusted confidence; contradictions grouped.
- **Prompt strategy:** cross-source corroboration; require ≥N independent sources for high-confidence facts; flag single-source and stale facts.
- **Failure recovery:** if it can't verify, it **downgrades** confidence rather than dropping the fact.

### Reasoning Agent
- **Input:** verified evidence, module scoring spec.
- **Output:** **claims** (each linked to supporting + contradicting evidence) and a candidate verdict with rationale chain.
- **Prompt strategy:** structured chain-of-reasoning kept internal; only the *justification* + evidence links are surfaced. Enforces "no claim without evidence".
- **Failure recovery:** if evidence insufficient for a required claim → mark "insufficient evidence", lower confidence, request re-plan.

### Reviewer Agent
- **Input:** claims + verdict + plan.
- **Output:** approve, or a gap/bias report routed back to Planner.
- **Prompt strategy:** adversarial self-critique ("what would make this wrong?"); checks coverage vs module checklist, over-reliance on weak sources, and unaddressed conflicts.
- **Failure recovery:** bounded re-plan loop (max K iterations) to avoid infinite cycles.

### Report Writer
- **Input:** approved claims, verdict, confidence, module template.
- **Output:** human-readable report (sections, sources, confidence, disclaimers) as structured doc + rendered PDF/MD.
- **Prompt strategy:** template-constrained generation; every sentence with a factual claim must carry a citation token that maps to evidence IDs.
- **Failure recovery:** if a citation can't resolve, the sentence is dropped or marked, never published unbacked.

### Memory Agent
- **Input:** completed run (evidence, claims, entities).
- **Output:** writes reusable knowledge to KG + vector index; on new runs, retrieves relevant prior evidence.
- **Value:** avoids re-fetching; builds compounding knowledge; respects tenancy (memory scoped per org unless global/public data).

### Simulation Agent
- **Input:** base run + changed inputs (what-if).
- **Output:** delta analysis; re-uses unaffected evidence, re-runs only impacted branches.
- **Prompt strategy:** sensitivity framing ("what changes if X?"); explicit diff of verdict/confidence.

## 4.4 Prompt Strategy (Cross-Agent)
- **Structured I/O:** all agents emit JSON validated against schemas; invalid → repair pass, then fail-safe.
- **Grounding:** extraction agents must include a verbatim source span for each fact.
- **Least-context:** agents receive only the slice they need (isolation) → cost + safety.
- **Separation of reasoning vs presentation:** internal reasoning is not shown verbatim; the *evidence-linked justification* is.
- **System-prompt hardening:** untrusted fetched content is wrapped/escaped and never treated as instructions (see [Security §prompt injection](10-security.md)).

## 4.5 Parallel Execution & Orchestration
- Orchestrator is **code**, not an LLM — it owns the DAG, concurrency, retries, checkpoints, budgets.
- Research tasks fan out concurrently (Celery group / async gather) with per-task timeouts.
- **Recommended flow engine:** LangGraph for expressing the agent graph, executed on Celery workers; evaluate **Temporal** for durable, resumable long runs at scale.
- **Checkpointing:** state persisted per stage so a run can resume after worker crash.

```mermaid
stateDiagram-v2
    [*] --> Planning
    Planning --> Researching: plan ready
    Researching --> Verifying: all/enough sources done or timed out
    Verifying --> Reasoning
    Reasoning --> Reviewing
    Reviewing --> Researching: gaps (max K loops)
    Reviewing --> Writing: approved
    Writing --> Complete
    Researching --> Degraded: sources failed
    Degraded --> Verifying
    Complete --> [*]
```

## 4.6 Failure Recovery Summary

| Failure | Handling |
|---------|----------|
| Source timeout/error | Retry+backoff → `source_unavailable` evidence → confidence penalty |
| LLM error/timeout | Gateway fallback model → retry → if all fail, partial report + honest state |
| Invalid structured output | Schema repair pass → fail-safe default |
| Re-plan loop non-convergence | Cap at K iterations → publish best-effort with lowered confidence + "review recommended" |
| Worker crash | Resume from last checkpoint |
| Budget exceeded | Stop gracefully, publish partial, flag cost cap |

## 4.7 Context Handling
- **Per-agent context windows** are assembled from: task spec + minimal entity data + relevant memory retrieval (top-k from vector index). Never the full run history.
- **Long inputs** are chunked and summarized by a cheap model before reaching the reasoning model.
- **Token accounting** per agent per run is recorded for cost control and optimization.

## 4.8 Evaluation & Safety
- **Golden-set evals** per module (known decisions with expected verdicts/evidence).
- **Spot-audit** pipeline: sample claims, human-verify, track error rate (guardrail metric).
- **Confidence calibration:** start heuristic (source count, agreement, recency, source tier); log outcomes to later train a calibrated model.
- **Advisory only:** the system never executes financial transactions or gives itself authority; high-impact verdicts can require a human-review gate.
