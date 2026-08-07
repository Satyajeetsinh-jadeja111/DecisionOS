# ADR-0006 — pgvector for Semantic Recall (No Separate Vector DB)

- **Status:** Accepted · **Date:** 2026-08-07

## Context
We want semantic recall — e.g. finding similar prior evidence/properties to reuse work and, later, to power memory. This needs vector similarity search. The question is *where* the vectors live.

## Decision
Use the **`pgvector`** extension inside our existing PostgreSQL, with an HNSW index on `evidence.embedding`. No separate vector database in the MVP.

## Alternatives
- **Dedicated vector DB (Pinecone, Weaviate, Qdrant):** higher recall/scale ceilings, advanced features. Rejected — another datastore to run, secure, sync, and pay for; unnecessary at MVP volumes.
- **No vectors at all:** simplest. Rejected — we want basic reuse/recall from day one and the schema should carry embeddings.

## Consequences
- ✅ One datastore; embeddings co-located with their rows (transactional, tenant-scoped via RLS); no sync pipeline.
- ⚠️ pgvector's scale/recall ceiling is lower than specialized engines and shares DB resources with OLTP → isolate to a replica/instance if it grows.
- ⚠️ Embedding model + dimensions must be chosen and versioned (an implementation detail to pin in Sprint 1).

## Future Migration
If vector workloads outgrow Postgres, move them to a dedicated engine **behind the `store` interface** — call sites don't change. Trigger: measured recall/latency limits at scale ([17](../17-migration-path.md)).
