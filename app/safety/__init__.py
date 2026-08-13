"""AI Safety boundary (minimal in M1.2 Batch 2; comprehensive subsystem is M3).

Provides deterministic input sanitization, PII redaction before provider egress,
a provider egress allow-list, and typed tool-argument validation. Enforced at the
`llm_gateway` choke point ([08-safety-and-security](../../docs-v2/08-safety-and-security.md)).
"""

from __future__ import annotations

from app.safety.egress import check_provider_allowed
from app.safety.errors import EgressNotAllowedError, SafetyError, ToolArgumentError
from app.safety.pii import redact_pii
from app.safety.sanitize import sanitize_text
from app.safety.tools import validate_tool_arguments

__all__ = [
    "EgressNotAllowedError",
    "SafetyError",
    "ToolArgumentError",
    "check_provider_allowed",
    "redact_pii",
    "sanitize_text",
    "validate_tool_arguments",
]
