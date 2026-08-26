"""Real HTTP connector scaffold for the business-location domain (M3).

Design (honest, not faked):
- Each connector maps one live data source to one or more checklist items.
- It is gated on an API key from settings; ``configured()`` is False when the key is
  blank, so the registry leaves it out and the illustrative stubs are used instead.
- ``fetch`` is SSRF/egress-guarded (``app.safety.validate_url``) before any network
  call. The provider-specific request/response mapping (``endpoint`` + ``parse``) is
  the remaining wiring; until implemented a configured connector degrades to
  ``ConnectorError`` (→ unavailable) rather than inventing data.

This keeps the boundary real (config, guard, registry, provenance) while never
presenting placeholder numbers as if they came from a live source.
"""

from __future__ import annotations

from typing import Any

from pydantic import SecretStr

from app.connectors.base import ConnectorError
from app.connectors.schemas import ConnectorResult, Finding, SourceMeta
from app.core.config import get_settings
from app.safety import validate_url


class RealHttpConnector:
    """Base for key-gated, SSRF-guarded HTTP connectors."""

    key: str = "real"
    _capabilities: tuple[str, ...] = ()

    def source(self) -> SourceMeta:  # pragma: no cover - overridden
        raise NotImplementedError

    def capabilities(self) -> tuple[str, ...]:
        return self._capabilities

    def _api_key(self) -> SecretStr | None:  # pragma: no cover - overridden
        raise NotImplementedError

    def configured(self) -> bool:
        key = self._api_key()
        return bool(key and key.get_secret_value())

    def endpoint(self, subject: dict[str, Any]) -> str:  # pragma: no cover - to wire
        raise NotImplementedError

    def parse(self, data: Any, subject: dict[str, Any]) -> list[Finding]:  # pragma: no cover
        raise NotImplementedError

    async def fetch(self, subject: dict[str, Any]) -> ConnectorResult:
        if not self.configured():
            raise ConnectorError(f"{self.key}: not configured (set the API key to enable)")
        url = self.endpoint(subject)
        validate_url(url)  # fail-closed SSRF/egress guard before any network I/O
        # Provider-specific request + response mapping is wired here (httpx GET → parse).
        raise ConnectorError(
            f"{self.key}: real fetch not implemented yet — implement endpoint()/parse() "
            "for this provider (the SSRF guard + key gating are in place)."
        )


class PlacesTrafficConnector(RealHttpConnector):
    """Foot/vehicle traffic + nearby competition (e.g. a Places/Maps API)."""

    key = "places"
    _capabilities = ("foot_traffic", "competition")

    def source(self) -> SourceMeta:
        return SourceMeta(key="places_api", name="Places/Maps API", tier="T2", license="commercial")

    def _api_key(self) -> SecretStr | None:
        return get_settings().places_api_key


class DemographicsConnector(RealHttpConnector):
    """Area purchasing power / demographics (e.g. a census/demographics API)."""

    key = "demographics"
    _capabilities = ("purchasing_power",)

    def source(self) -> SourceMeta:
        return SourceMeta(
            key="demographics_api", name="Demographics API", tier="T1", license="public-data"
        )

    def _api_key(self) -> SecretStr | None:
        return get_settings().demographics_api_key


class ListingsConnector(RealHttpConnector):
    """Commercial property listings for rent/sale (e.g. a listings API)."""

    key = "listings"
    _capabilities = ("property_availability", "operating_costs")

    def source(self) -> SourceMeta:
        return SourceMeta(
            key="listings_api", name="Commercial Listings API", tier="T2", license="commercial"
        )

    def _api_key(self) -> SecretStr | None:
        return get_settings().listings_api_key


def business_real_connectors() -> list[RealHttpConnector]:
    """All real connectors for the domain (the registry keeps only the configured ones)."""
    return [PlacesTrafficConnector(), DemographicsConnector(), ListingsConnector()]
