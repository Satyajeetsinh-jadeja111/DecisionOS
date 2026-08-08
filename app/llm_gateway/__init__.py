"""The single choke point for ALL model and tool access (ADR-0009): provider
routing, retries/fallback, caching, budget enforcement, prompt-injection
sanitization, output validation, and cost/token logging. Direct provider-SDK
imports elsewhere are lint-blocked (§15.5). Implemented from M1.2.
"""
