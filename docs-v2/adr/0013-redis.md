# ADR-0013 — Redis for Queue, Cache, Rate Limits, and SSE Fan-out

- **Status:** Accepted · **Date:** 2026-08-07

## Context
We need: a job queue to hand report runs from `api` to `worker`; a cache (fetch/extraction/prompt responses); rate-limit counters; and a pub/sub channel to fan run-progress events out to SSE clients across api replicas.

## Decision
Use **Redis 7** for all four: the run **queue**, the **cache** ([09](../09-cost-governance.md)), **token-bucket rate limits** ([08](../08-safety-and-security.md)), and **run-progress fan-out** (Redis Streams) to SSE.

## Alternatives
- **A dedicated broker (RabbitMQ/SQS) + separate cache (Memcached) + separate pub/sub:** best-of-breed. Rejected — multiple systems to run for needs Redis covers well at our scale.
- **Postgres as the queue (SKIP LOCKED):** one fewer system. Considered — we still want Redis for cache/rate-limit/SSE, and the run **state** lives in Postgres anyway ([ADR-0014](0014-orchestration.md)); Redis as the queue keeps hot-path load off the primary DB.

## Consequences
- ✅ One dependency for four needs; ubiquitous, managed offerings everywhere; simple ops.
- ⚠️ Redis is not a durable workflow engine — durability of run **state** lives in Postgres ([ADR-0014](0014-orchestration.md)); Redis delivery is at-least-once, so stages must be idempotent.
- ⚠️ A shared component → size it and monitor it.

## Future Migration
If queueing needs outgrow Redis (durability guarantees, complex routing), swap the queue for a dedicated broker or adopt Temporal — the run state-machine in Postgres is the source of truth, so the queue is replaceable ([ADR-0014](0014-orchestration.md), [17](../17-migration-path.md)).
