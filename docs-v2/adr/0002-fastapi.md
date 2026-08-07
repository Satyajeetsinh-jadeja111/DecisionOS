# ADR-0002 — FastAPI as the Backend Framework

- **Status:** Accepted · **Date:** 2026-08-07

## Context
The backend is I/O-bound (many concurrent external calls per run), must stream progress (SSE), needs strong typing/validation for safety, and lives in the Python AI ecosystem (LLM SDKs, extraction, eval tooling).

## Decision
Use **FastAPI** (Python 3.12) with Pydantic v2 and async I/O for both the `api` HTTP surface and shared application code.

## Alternatives
- **Django / DRF:** batteries-included, admin, ORM. Rejected — heavier, sync-first; async story weaker; more than we need.
- **Flask:** minimal. Rejected — no first-class async/typing/validation; more glue.
- **Node/NestJS or Go:** great HTTP performance. Rejected — moves us away from the Python AI/eval ecosystem, splitting the stack.

## Consequences
- ✅ Native async fits fan-out research + SSE; Pydantic gives boundary validation (a safety asset); OpenAPI generated for free; same language as the AI/eval code.
- ⚠️ Requires async discipline (no blocking calls in the loop) — codified in [16-coding-standards](../16-coding-standards.md).

## Future Migration
FastAPI apps are ASGI and horizontally scalable behind any container host; if a specific hot path ever needs another language, it can be extracted as a service behind the same API contract.
