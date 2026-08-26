"""Domain registry. Property is the only domain in the MVP (ADR-0011).

A domain is a code-level config object; adding one later is a sibling config, not
an SDK. Other packages resolve domains via ``get_domain(key)``.
"""

from __future__ import annotations

from app.domain.base import ChecklistItem, DomainConfig
from app.domain.business_location import BUSINESS_LOCATION
from app.domain.property import PROPERTY

_DOMAINS: dict[str, DomainConfig] = {
    PROPERTY.key: PROPERTY,
    BUSINESS_LOCATION.key: BUSINESS_LOCATION,
}


def get_domain(key: str) -> DomainConfig:
    """Return the domain config for ``key``. Raises ``KeyError`` if unknown."""
    return _DOMAINS[key]


def domain_keys() -> tuple[str, ...]:
    return tuple(_DOMAINS)


__all__ = [
    "BUSINESS_LOCATION",
    "PROPERTY",
    "ChecklistItem",
    "DomainConfig",
    "domain_keys",
    "get_domain",
]
