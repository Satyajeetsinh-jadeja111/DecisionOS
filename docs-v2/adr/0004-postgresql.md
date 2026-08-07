# ADR-0004 — PostgreSQL as the Primary Datastore

- **Status:** Accepted · **Date:** 2026-08-07

## Context
We need a reliable system of record (users, orgs, decisions, runs, evidence, reports, billing), tenant isolation, flexible document-shaped payloads, and semantic recall — with the **fewest moving parts** a small team can operate.

## Decision
Use **PostgreSQL 16** as the single primary datastore, leveraging relational tables, **JSONB** ([ADR-0005](0005-jsonb.md)), **pgvector** ([ADR-0006](0006-pgvector.md)), and **Row-Level Security** ([ADR-0015](0015-row-level-security.md)).

## Alternatives
- **Postgres + a separate document DB (Mongo) + a vector DB (Pinecone/Weaviate) + a graph DB (Neo4j):** best-of-breed per capability. Rejected — four datastores to operate, sync, back up, and secure; massive ops cost for no early payoff.
- **MySQL:** solid RDBMS. Rejected — weaker JSONB, no native vector, weaker RLS story.
- **NoSQL-first:** Rejected — we need transactions, joins, constraints, and auditability for a trust product.

## Consequences
- ✅ One engine covers relational + document + vector; transactions + constraints + RLS; mature ops, PITR, managed offerings everywhere.
- ⚠️ Mixed workloads (OLTP + JSONB + vector ANN) share one engine → watch contention; isolate vector to a replica/instance if it grows.
- ⚠️ Complex multi-hop relationship queries are awkward in SQL — acceptable; we don't need them in the MVP.

## Future Migration
Graph capability is added later as a **derived read-model** projected from Postgres (system of record stays Postgres) behind a `GraphRepository` — no data migration ([ADR-0006](0006-pgvector.md), [05 §5.8](../05-data-model.md), [17](../17-migration-path.md)). Vector or analytics workloads can move to dedicated instances behind the `store` interface.
