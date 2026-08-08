# 9 — Cost Governance (V2 Lean)

> At LLM + external-API prices, an ungoverned run pipeline can bankrupt a startup with a single bad loop or a spike of abusive traffic. The `cost` package makes spend **bounded, predictable, and observable** — a survival subsystem, not an optimization.

## 9.1 The controls (six layers of protection)

| Control | What it prevents | Where enforced |
|---------|------------------|----------------|
| **Per-run budget** | A single run running away (loops, oversized fetches) | `llm_gateway` — hard token/$ cap per run; stop gracefully, emit partial |
| **Per-tenant budget** | One tenant consuming everything | `cost` — daily/monthly spend + run quota per plan |
| **Connector quotas** | Blowing external API rate limits / spend | `connectors` scheduler — token buckets per source, fair-share across tenants |
| **LLM routing** | Paying for a frontier model on cheap tasks | `llm_gateway` — cheap model for extraction/classification, strong model only for reasoning/report |
| **Caching** | Re-fetching / re-computing identical work | `cost` + `store` — fetch cache + prompt/response cache |
| **Admission control** | System-wide overload / cost surge | `api` — a run is only admitted if tenant budget + global capacity allow; else queued or rejected with clear message |

## 9.2 Budget enforcement flow
```mermaid
flowchart TD
    REQ[POST run] --> ADM{Admission control}
    ADM -- tenant over budget --> R1[402/quota: upgrade path]
    ADM -- global capacity full --> R2[Queued: user informed]
    ADM -- ok --> RUN[Run starts with a run-budget]
    RUN --> STEP[Each gateway call checks remaining budget]
    STEP -- within budget --> CONT[Continue]
    STEP -- would exceed --> STOP[Stop gracefully -> partial report + flag]
    RUN --> METER[Emit usage_event per step: tokens, connector calls, $]
    METER --> DASH[Cost dashboards + anomaly alerts]
```

## 9.3 LLM routing policy
The MVP provider is the **Google Gemini API** ([ADR-0016](adr/0016-gemini-mvp-provider.md)); routing selects between Gemini models (configurable; confirm exact IDs at M1.2). No self-hosted models.

| Task | Gemini model (default) | Why |
|------|------------------------|-----|
| Extraction / classification / summarization of fetched content | **Gemini Flash** (`gemini-2.5-flash`) — cost-efficient | High volume, low reasoning need |
| Reasoning + verification, report generation | **Gemini Pro** (`gemini-2.5-pro`) — reasoning-heavy | Quality where it matters |
| Retries/fallback | Retry / alternate Gemini model | Resilience (single-provider MVP; another provider is a future adapter) |

Routing lives entirely in the gateway, so models are swappable per task via config
(`DECISIONOS_GEMINI_MODEL`, `DECISIONOS_GEMINI_MODEL_REASONING`) — and comparable via the eval harness ([07](07-evaluation-and-outcomes.md)).

**Token metering:** Gemini is priced per **input and output tokens per model**. The `cost` boundary records input+output tokens per Gemini model per run, estimates spend from a small, updatable per-model pricing table (where pricing is known), and feeds per-run budgets + admission control (§9.1–9.2). This is metering only — **not** a billing system.

## 9.4 Caching strategy
| Cache | Key | TTL | Benefit |
|-------|-----|-----|---------|
| **Fetch cache** | source + normalized query/target | per-source freshness policy | Avoid re-hitting external APIs across runs (respecting license terms) |
| **Extraction cache** | hash(sanitized content + extraction prompt version) | long | Skip re-extracting identical content |
| **Prompt/response cache** | hash(prompt + model + params) | short–medium | De-dupe identical model calls within/near a run |

Cache reuse respects tenancy and licensing: cross-tenant reuse is allowed **only** for non-tenant-specific, redistributable source data; anything tenant-specific is tenant-scoped ([08](08-safety-and-security.md §B.6)).

## 9.5 Metering & observability
- Every model call and connector call emits a `usage_event` (tokens, count, $), attributed to `run_id` + `org_id`.
- `report_run.cost_usd` / `tokens` aggregate per run.
- Dashboards: cost per run, per tenant, per model, per connector; **anomaly alerts** on spikes.
- Cost-per-report is a tracked product metric ([01](01-vision-and-product.md) guardrail).

## 9.6 Plan limits (example)
| Plan | Runs/mo | Per-run budget | Tenant monthly cap |
|------|---------|----------------|--------------------|
| Free | 1–2 | shallow only | tight |
| Pro | ~20 | deep | plan-based |
| (Beta) Team | higher | deep | negotiated |

---
### Why / Alternatives / Trade-offs / Migration
- **Why first-class:** unbounded spend is a top startup-killer for AI products.
- **Alternatives:** trust provider dashboards + manual monitoring — rejected: reactive, too late.
- **Trade-offs:** hard budgets can truncate a run into a partial report — we make that explicit and honest rather than silently expensive.
- **Migration:** the same controls scale to enterprise (per-seat/per-department budgets, chargeback) without redesign.
