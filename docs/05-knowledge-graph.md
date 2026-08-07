# 5 — Knowledge Graph

## 5.1 Purpose
The Knowledge Graph (KG) is DecisionOS's memory and reasoning substrate. It stores **entities**, the **relationships** among them, the **evidence** that supports each fact, and the **confidence / provenance / versioning** metadata that make the platform auditable and enable knowledge reuse across decisions.

## 5.2 Design Principles
- **Property graph** model (nodes + typed edges + properties).
- **Every fact is provenance-bearing** — nodes/edges reference the evidence and source that assert them.
- **Bitemporal** — track both *valid time* (when a fact was true in the world) and *transaction time* (when we learned it).
- **Confidence-weighted** — nodes/edges carry a confidence score.
- **Tenant-scoped** — private facts are org-scoped; public/reference facts can be shared.
- **Module-extensible** — modules declare new entity/edge types without core changes.

## 5.3 Core Entity Types

| Entity | Description | Key properties |
|--------|-------------|----------------|
| `Decision` | The user's question | type, module, status, verdict |
| `Subject` | The thing being decided about (Property, Company, Site, Asset…) | canonical id, type |
| `Location` | Geospatial place | lat/lng, address, admin regions |
| `Person` / `Organization` | Actors (owner, seller, party) | name, identifiers |
| `Evidence` | Atomic sourced fact | statement, value, unit, confidence, valid_from/to |
| `Source` | Where evidence came from | name, url, tier, license, reliability |
| `Claim` | Reasoned assertion in a report | statement, verdict-contribution, confidence |
| `Risk` / `Opportunity` | Derived factors | category, severity, likelihood |
| `Report` | Generated output | version, created_at |

Module-specific examples (Property): `ZoningRecord`, `Lien`, `FloodZone`, `Comparable`, `CourtCase`, `Permit`.

## 5.4 Relationship Types (edges)

| Edge | From → To | Meaning |
|------|-----------|---------|
| `ABOUT` | Decision → Subject | the decision concerns this subject |
| `LOCATED_AT` | Subject → Location | placement |
| `OWNED_BY` | Subject → Person/Org | ownership |
| `SUPPORTS` | Evidence → Claim | evidence backs a claim |
| `CONTRADICTS` | Evidence → Claim | evidence opposes a claim |
| `DERIVED_FROM` | Claim → Evidence | provenance of reasoning |
| `SOURCED_FROM` | Evidence → Source | where the fact came from |
| `INDICATES` | Evidence → Risk/Opportunity | signal detection |
| `CONTRIBUTES_TO` | Claim/Risk → Decision verdict | verdict influence + weight |
| `RELATED_TO` | any ↔ any | typed generic association |
| `SUPERSEDES` | Evidence → Evidence | newer fact replaces older |

## 5.5 Graph Schema (illustrative)

```mermaid
graph LR
    D[Decision] -->|ABOUT| S[Subject: Property]
    S -->|LOCATED_AT| L[Location]
    S -->|OWNED_BY| O[Organization]
    E1[Evidence: clear title] -->|SOURCED_FROM| SR1[Source: Land Registry]
    E1 -->|SUPPORTS| C1[Claim: No ownership disputes]
    E2[Evidence: pending lien] -->|SOURCED_FROM| SR2[Source: Court Records]
    E2 -->|CONTRADICTS| C1
    E2 -->|INDICATES| R1[Risk: Legal encumbrance]
    C1 -->|CONTRIBUTES_TO| D
    R1 -->|CONTRIBUTES_TO| D
    E3[Evidence: flood zone A] -->|SOURCED_FROM| SR3[Source: Weather/Gov]
    E3 -->|INDICATES| R2[Risk: Flood exposure]
    R2 -->|CONTRIBUTES_TO| D
```

## 5.6 Evidence Object (canonical shape)

```json
{
  "id": "evd_01H...",
  "statement": "Property at 12 Oak St has an active lien of $18,400",
  "value": 18400, "unit": "USD",
  "entity_refs": ["subj_property_123"],
  "source": {
    "id": "src_court_recs", "name": "County Court Records",
    "url": "https://...", "tier": "primary_official",
    "license": "public_record", "reliability": 0.93
  },
  "snapshot_ref": "s3://evidence/raw/....html",
  "extraction_span": "…active lien in the amount of $18,400…",
  "confidence": 0.88,
  "valid_from": "2026-05-01", "valid_to": null,
  "observed_at": "2026-08-07T10:22:00Z",
  "supersedes": null,
  "tenant_id": "org_abc"
}
```

## 5.7 Metadata Model

| Metadata | On | Why |
|----------|----|-----|
| **Provenance** | evidence, claim | who/what/where asserted it |
| **Source tier** | source | primary-official > commercial > secondary > social |
| **Reliability** | source | learned/assigned trust weight |
| **License** | evidence, source | redistribution rights (critical, legal) |
| **Confidence** | evidence, claim, node, edge | uncertainty propagation |
| **Valid time / Transaction time** | evidence | bitemporal history |
| **Tenant** | all private nodes/edges | isolation |

## 5.8 Versioning
- **Immutable evidence:** evidence is never edited; corrections create a new evidence node with `SUPERSEDES` → prior. Reports reference evidence *versions*, so an old report remains reproducible.
- **Snapshots:** each run can pin a KG snapshot (as-of transaction time) for reproducibility.
- **Node/edge history:** transaction time enables "what did we know on date X".

## 5.9 Confidence Model (v1 heuristic → learned)
Evidence confidence factors: source tier, source reliability, recency (decay), corroboration count, extraction certainty.

Claim confidence ≈ weighted aggregation of supporting vs contradicting evidence:
```
claim_conf = f(Σ w_support·conf_support − λ·Σ w_contradict·conf_contradict, coverage)
```
Decision confidence = module-weighted aggregation of contributing claims/risks, penalized by unresolved conflicts and missing sources. **Methodology is shown to users.** Later, calibrate against audited outcomes.

## 5.10 Storage Strategy
- **v1:** property graph in **PostgreSQL** (Apache AGE extension) + evidence in relational tables + `pgvector` for semantic search. One engine → simpler ops.
- **Scale:** migrate traversal-heavy workloads to **Neo4j** behind a `GraphRepository` interface; keep Postgres as system of record.
- **Retrieval:** hybrid — graph traversal for structured relationships + vector search for semantic recall (Memory Agent).

## 5.11 Reuse & Memory
The Memory Agent queries the KG/vector index before planning: if fresh, in-license evidence about a Subject/Location already exists (respecting tenancy & freshness thresholds), it is reused instead of re-fetched — reducing cost/latency and compounding knowledge over time.
