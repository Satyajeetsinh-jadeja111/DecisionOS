# ADR-0014 — Orchestration: DB-Backed State-Machine + Redis Queue (Not Celery/Temporal)

- **Status:** Accepted · **Date:** 2026-08-07

## Context
A report run is a multi-stage, multi-minute process (Plan → Research → Reason+Verify → Report) that must stream progress, survive worker crashes, and be resumable — without silently double-charging or duplicating work. The V1 blueprint carried *three* overlapping options (LangGraph + Celery + "evaluate Temporal"); three options is itself complexity.

## Decision
Use a **DB-backed run state-machine** as the source of truth (`report_run.status` + `stage` + `checkpoint` JSONB) plus a **Redis queue** ([ADR-0013](0013-redis.md)) for work delivery. Stages are **idempotent**; a periodic **reaper** requeues runs stuck past a stage timeout, resuming from the last checkpoint. **No Celery, no Temporal, no LangGraph in the MVP.**

## Alternatives
- **Celery:** popular task queue. Rejected for the orchestrator — it's task-oriented, not a durable *workflow* engine; multi-stage stateful runs with checkpoint/resume are its weak spot; adds config surface. (We may still use a simple Redis+worker pattern, which is effectively lighter than Celery.)
- **Temporal:** purpose-built durable workflows. Rejected *for now* — powerful but operationally heavy (server/cluster) and premature pre-PMF; it's the designated upgrade later.
- **LangGraph as the runtime:** graph expression. Rejected — unnecessary machinery for a 4-step linear pipeline; the state-machine is clearer.

## Consequences
- ✅ Minimal moving parts; run state is queryable in the same DB (powers SSE, history, admin); resumable via reaper; one obvious source of truth.
- ✅ Idempotent stages give safe at-least-once execution.
- ⚠️ We hand-roll the reaper/state transitions (a small, well-tested amount of code); this pattern suits *tens* of concurrent runs, not thousands.

## Future Migration
When run volume/duration or reliability needs outgrow this, **replace the executor with Temporal** — stages are already idempotent and checkpointed, so the migration is swapping the runner, not re-architecting the pipeline ([03 §3.4](../03-architecture.md), [17](../17-migration-path.md)).
