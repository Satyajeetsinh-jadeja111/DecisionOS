"""Typed safety errors (fail-closed). Raised by the gateway/pipeline, not the HTTP
layer directly; callers decide how to surface them.
"""

from __future__ import annotations


class SafetyError(Exception):
    """Base class for safety-boundary violations."""


class EgressNotAllowedError(SafetyError):
    """A provider/endpoint outside the egress allow-list was attempted."""


class ToolArgumentError(SafetyError):
    """Tool/function arguments failed typed validation."""
