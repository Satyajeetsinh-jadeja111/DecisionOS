"""Real (HTTP) connectors for the business-location domain (M3 scaffold).

Each connector is a slot for a live data source: it is SSRF/egress-guarded and gated
on an API key. With no key configured it reports itself unavailable, so the pipeline
falls back to the illustrative stubs — nothing is faked. Wiring a source = set its key
and implement its ``endpoint``/``parse`` (provider-specific response mapping).
"""

from __future__ import annotations

from app.connectors.real.business import business_real_connectors

__all__ = ["business_real_connectors"]
