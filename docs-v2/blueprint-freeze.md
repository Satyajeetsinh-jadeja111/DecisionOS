# Blueprint Freeze — DecisionOS

> **Purpose:** to lock the architecture and product scope so implementation can proceed on stable ground. After this freeze, **no undocumented architectural change is permitted** — changes go through the process in §8.

---

## 1. Freeze record
| Field | Value |
|-------|-------|
| **Architecture version** | **V2 Lean — v2.0.0** |
| **Freeze date** | 2026-08-07 |
| **Baseline documents** | [`docs-v2/`](00-README.md) (18 blueprint docs) + [`adr/`](adr/README.md) (ADR-0001…0015) + [Founder Decision Pack](founder-decision-pack.md) + [Decision Quality Spec](decision-quality-specification.md) |
| **Supersedes** | V1 blueprint in `../docs/` (reference/migration only) |
| **Status** | **Frozen for MVP implementation** |
| **Owner** | CTO / Principal Engineer |

## 2. Major decisions (locked)
Each is backed by an ADR; see [`adr/`](adr/README.md).
| Area | Decision | ADR |
|------|----------|-----|
| Architecture | Modular monolith, `api` + `worker` | 0001 |
| Backend | FastAPI (Python 3.12) | 0002 |
| Frontend | Next.js + React + TypeScript | 0003 |
| Data | PostgreSQL + JSONB + pgvector (one datastore) | 0004–0006 |
| AI | Four roles (Plan/Research/Reason+Verify/Report) | 0007 |
| Research | Tool/connector-based | 0008 |
| AI access | Single LLM/Tool Gateway | 0009 |
| Confidence | Qualitative bands (rubric-computed) | 0010 |
| Scope | Property-only MVP, domain-config (no SDK) | 0011 |
| Dev env | Docker Compose | 0012 |
| Infra | Redis; DB state-machine + Redis queue (no Celery/Temporal) | 0013–0014 |
| Tenancy | Row-Level Security (enforced in api & worker) | 0015 |
| First-class subsystems | Trust, Explainability, Evaluation, Outcomes, Safety, Cost Governance | docs 06–10 |

## 3. Product scope (frozen)
- **In:** exactly the MVP list in the [Founder Decision Pack §6](founder-decision-pack.md) and [PRD](02-prd.md).
- **North Star:** Trusted Reports Delivered per Week ([Founder Pack §5](founder-decision-pack.md)).
- **Quality bar:** the [Decision Quality Specification](decision-quality-specification.md) is binding.

## 4. Deferred features (with triggers)
Locked as *out of MVP*; each has a re-entry trigger in [17-migration-path](17-migration-path.md):
Graph DB · specialized agents · module SDK · marketplace · numeric confidence · advanced simulation · public API · SSO/fine-grained RBAC/VPC/SLA · Kubernetes/multi-region · real-time collaboration · native mobile · (maps view = MVP-stretch).

## 5. Migration strategy (summary)
Two invariants make every deferred capability **additive, not a rewrite**: the **`domain` config** seam and the **`llm_gateway`** choke point. The full deferral ledger (trigger + path + seam per capability) is [17-migration-path](17-migration-path.md). **We do not build a deferred capability before its trigger fires.**

## 6. Open questions (must be answered, but do not block Sprint 0)
| # | Question | Owner | Needed by |
|---|----------|-------|-----------|
| OQ-1 | The specific 5–8 Property data sources (coverage + license) | Founder + Legal | Sprint 1 (M1.2) |
| ~~OQ-2~~ ✅ **Resolved (2026-08-08)** | LLM provider behind the gateway | **Google Gemini API** (hosted, not local AI) — [ADR-0016](adr/0016-gemini-mvp-provider.md). Adapter built in M1.2. |
| OQ-3 | Embedding model + dimensions for pgvector | Principal Eng | Sprint 1 |
| OQ-4 | Managed cloud vendor (Postgres/Redis/container host) | CTO | Before first prod deploy (M0) |
| OQ-5 | Report export priority (shareable web vs PDF first) | Product | M4 |
| OQ-6 | Human-review trigger policy for MVP (spot-audit thresholds) | Product + Eng | M3 |
| OQ-7 | Launch geography (drives which sources are licensable) | Founder | Sprint 1 |

## 7. Engineering rules (in force from Sprint 0)
1. **No claim without evidence**; **confidence band from `trust`, not the model.**
2. **All** model/tool calls go through `llm_gateway` (lint-enforced).
3. **All** DB access via `store`, which always sets the RLS org context (api & worker).
4. Treat all fetched/external content as **untrusted data**; it passes `safety` sanitization.
5. **Eval regression is a release gate**; gated quality metrics ([Quality Spec §6](decision-quality-specification.md)) block merges.
6. Typed everywhere; validate every model output against a schema.
7. Every model/connector call logs `run_id`, tokens, latency, cost.
8. Conventional Commits; small single-purpose PRs; green CI + review required; no direct pushes to `main`.
9. **No undocumented architectural change** (see §8).

## 8. Change-management process (after freeze)
An **architectural change** = anything that alters a locked decision (§2), the data model, a package boundary, an external dependency, a security/tenancy control, or the quality bar.

**Process:**
1. **Propose** — open a **new ADR** (status `Proposed`) using the standard format, linking the decision(s) it changes.
2. **Justify** — include *why now*, alternatives, trade-offs, migration/rollback, and impact on the Quality Spec + North Star.
3. **Review** — CTO/Principal Eng (+ Product if scope/quality is affected) approve or reject; discussion recorded in the ADR.
4. **Decide** — on approval, set the new ADR `Accepted` and mark the superseded ADR `Superseded by ADR-XXXX`; update affected `docs-v2/` docs in the same PR.
5. **Version** — bump the architecture version (semver: patch = clarification, minor = additive change, **major = breaking/locked-decision reversal**) and add a row to §9.
6. **Non-architectural** changes (features within scope, refactors that respect boundaries, bug fixes) follow the normal PR flow — no ADR needed.

**Hard rule:** code that violates a locked decision without an Accepted ADR is not merged. CI boundary checks (import-linter, gateway/store lint rules) enforce the mechanical parts.

## 9. Version log
| Version | Date | Change |
|---------|------|--------|
| v2.0.0 | 2026-08-07 | Initial V2 Lean freeze for MVP implementation |
| v2.1.0 | 2026-08-08 | Resolved OQ-2: **Google Gemini API** is the MVP LLM provider (hosted, not local AI), behind the provider-agnostic `app/llm_gateway/`. Additive — no locked decision reversed; ADR-0009 stands. See [ADR-0016](adr/0016-gemini-mvp-provider.md). |

---
### Why / Alternatives / Trade-offs / Migration
- **Why freeze:** churn during build is the top source of wasted effort; a freeze + a clear change process gives stability *and* a legitimate path to evolve.
- **Alternatives:** keep everything fluid ("stay agile") — rejected: agility ≠ undocumented drift; unmanaged architectural change is how small teams accrete accidental complexity.
- **Trade-offs:** a little process friction on architectural changes (deliberately — that friction is the point).
- **Migration:** the change process *is* the migration mechanism; combined with [17](17-migration-path.md), the frozen baseline can evolve safely into the platform.
