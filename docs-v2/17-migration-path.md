# 17 — Migration Path (Lean → Platform)

> The purpose of this document is to prove that **every V2 simplification is a deferral, not a dead end.** Each deferred capability has a defined **trigger** (when to build it), a **path** (how, without a rewrite), and the **seam** already left in V2 to make it additive.

## 17.1 Guiding rule
**Never build a capability before its trigger fires.** Triggers are evidence-based (volume, demand, deals, measured pain) — not calendar dates. This prevents re-accumulating the very complexity V2 removed.

## 17.2 The deferral ledger

| Capability | Deferred from | **Trigger to build** | Migration path | V2 seam that makes it additive |
|------------|---------------|----------------------|----------------|--------------------------------|
| **Second domain** (e.g. Business/Agri) | Multi-domain platform | PMF on Property demonstrated | Add a sibling **domain config** package + its connector set; no core edits | `domain/` config abstraction; every other package reads config, none hardcodes "property" ([15](15-folder-structure.md §15.5)) |
| **Module SDK** | Domain framework | **Third** domain shipped (rule of three) | Extract the stable seams from 3 real domain configs into a versioned SDK | The 4-role pipeline + gateway + connector interface are already the de-facto contract |
| **Marketplace** | Ecosystem | External demand to author domains/connectors | Add publishing/registry + rev-share on top of the SDK | Uniform connector interface + license metadata ([10](10-connectors.md)) |
| **Graph database** | Cross-decision intelligence | Multi-hop, cross-decision queries become valuable & slow in SQL | Populate a graph as a **derived read-model** from existing tables behind a `GraphRepository`; Postgres stays system of record | Stable `subject_ref` identity + explicit relationship rows ([05](05-data-model.md §5.8)) |
| **Specialized agents** | Multi-agent AI | Evals show the 4-role loop is insufficient for specific hard cases | Promote a role (e.g. Verification) or a checklist item into a dedicated agent behind the gateway | Roles are typed functions behind the gateway; adding an agent is additive ([04](04-ai-pipeline.md §4.6)) |
| **Numeric calibrated confidence** | Confidence model | Enough **outcome data** to calibrate honestly | Train a calibrator on the rubric's per-item scores + outcomes; keep bands as the UI default | Rubric emits per-item scores; `outcome` table collects reality ([06](06-trust-and-explainability.md), [07](07-evaluation-and-outcomes.md)) |
| **Advanced simulation / what-if** | Simulation | Users repeatedly ask "what if X changes?" | Add a simulation entry that clones a run and varies inputs; start with **full re-run**, add dependency-aware partial re-run only if needed | Immutable evidence + run cloning are natural; no schema change |
| **Durable workflow engine** (Temporal) | Orchestration | Run volume/duration outgrows the DB+Redis state-machine | Replace the state-machine executor with Temporal; stages are already idempotent + checkpointed | `report_run.stage/checkpoint` state-machine + idempotent stages ([03](03-architecture.md §3.4)) |
| **Kubernetes / multi-region** | Infra scale | Traffic/enterprise SLAs demand it | Repackage the two containers as K8s workloads; add regions | Already containerized; managed data services ([13](13-devops.md)) |
| **Public API + partners** | Integrations | Partner demand (agents, lenders) | Add API-key auth + scopes + webhooks to existing handlers | Same handlers; auth is the only addition ([11](11-api-spec.md)) |
| **Service extraction** (split the monolith) | Distributed system | A package becomes an independent scaling/ownership bottleneck | Put a network interface in front of the package; boundary rules guarantee no hidden coupling | Import-linter-enforced package boundaries ([15](15-folder-structure.md §15.5)) |
| **Enterprise security** (SSO/SAML, fine-grained RBAC, per-tenant KMS, SOC2) | Enterprise | First enterprise deals | Add SSO providers, OPA-style policies, per-tenant keys at the existing auth/RLS/gateway seams | Auth, RBAC, RLS, audit already present and multi-tenant ([08](08-safety-and-security.md)) |

## 17.3 Phase-to-capability map
```mermaid
flowchart LR
    subgraph MVP
      A[4 roles] --- B[Postgres+pgvector] --- C[Bands] --- D[5-8 connectors]
    end
    subgraph Beta
      E[Public API] --- F[Numeric confidence\nfrom outcomes] --- G[More connectors]
    end
    subgraph Enterprise
      H[SSO + fine RBAC] --- I[K8s/multi-region] --- J[Temporal if needed]
    end
    subgraph Platform
      K[2nd/3rd domain] --- L[Module SDK] --- M[Graph read-model] --- N[Specialized agents] --- O[Marketplace]
    end
    MVP --> Beta --> Enterprise --> Platform
```

## 17.4 What we must NOT do
- Do not build the SDK before the third domain.
- Do not add the graph before a real, measured traversal need.
- Do not split the monolith before a package is a proven bottleneck.
- Do not introduce a numeric confidence score before outcome data can calibrate it.

Each of these is a place where V1 over-invested; V2's discipline is precisely *not* doing them early.

## 17.5 The invariant that makes it all work
Two seams, held rigorously from day one, make every migration additive:
1. **The `domain` config abstraction** — the only place a domain is defined.
2. **The `llm_gateway` choke point** — the only path to models/tools.

Keep those two clean and every item in §17.2 is an addition, never a rewrite. That is the whole bet of V2: **the smallest architecture that can still become the billion-dollar platform.**
