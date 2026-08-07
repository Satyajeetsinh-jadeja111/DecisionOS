# ADR-0003 — Next.js + React + TypeScript Frontend

- **Status:** Accepted · **Date:** 2026-08-07

## Context
The frontend's job is to make **evidence, confidence, and reasoning legible** and to stream live run progress. We need SEO for the PLG/content GTM, fast first render, strong typing for a data-dense UI, and shareable public report pages.

## Decision
Use **Next.js (App Router) + React + TypeScript + Tailwind**, with Radix headless primitives for accessibility. Server Components for data; TanStack Query for client cache; SSE for progress.

## Alternatives
- **Plain React SPA (Vite):** simpler build. Rejected — weaker SEO/SSR; public shareable report pages benefit from server rendering.
- **SvelteKit / Vue/Nuxt:** viable. Rejected — smaller hiring pool and ecosystem than React for this team.
- **Server-rendered templates (e.g. HTMX + FastAPI):** fewer moving parts. Rejected — the report/evidence UI is interactive and data-dense; React scales better here.

## Consequences
- ✅ SSR/streaming for SEO + fast render; huge ecosystem/hiring pool; typed API client from OpenAPI; a11y via Radix.
- ⚠️ A separate Node build/deploy alongside the Python services; JS toolchain to maintain.

## Future Migration
Component library + design tokens carry into Team/Enterprise surfaces without redesign; the app can move to any static/edge host or add native mobile later without backend changes.
