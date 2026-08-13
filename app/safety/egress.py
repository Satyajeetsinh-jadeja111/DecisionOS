"""Provider egress allow-list ([08 §A.2/A.4]).

Provider-agnostic: the gateway checks a provider name against an approved set
before making any call, so an unapproved provider fails closed rather than
reaching an arbitrary destination. The concrete Gemini endpoint is additionally
constrained inside the Gemini adapter when it is added (Batch 8).
"""

from __future__ import annotations

from collections.abc import Iterable

from app.safety.errors import EgressNotAllowedError


def check_provider_allowed(provider_name: str, allowed: Iterable[str]) -> None:
    if provider_name not in set(allowed):
        raise EgressNotAllowedError(f"provider {provider_name!r} is not on the egress allow-list")
