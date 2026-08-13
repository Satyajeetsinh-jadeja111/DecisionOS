"""Deterministic PII redaction before provider egress ([08 §A.2]).

Redacts **incidental** PII categories that are reliably regex-detectable: email,
national-ID (SSN-style), payment-card-like numbers, IPv4, and phone numbers. The
deliberate subject (e.g. a property address) is *not* a redacted category — it is
handled by field minimization in the pipeline. Name/NER-based redaction is part of
the comprehensive M3 subsystem, not this deterministic MVP boundary.
"""

from __future__ import annotations

import re

# Order matters: more specific patterns first.
_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\b[\w.%+-]+@[\w.-]+\.[A-Za-z]{2,}\b"), "[REDACTED_EMAIL]"),
    (re.compile(r"\b\d{3}-\d{2}-\d{4}\b"), "[REDACTED_SSN]"),
    (re.compile(r"\b(?:\d[ -]?){13,19}\b"), "[REDACTED_CARD]"),
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"), "[REDACTED_IP]"),
    (
        re.compile(r"\b(?:\+?\d{1,3}[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}\b"),
        "[REDACTED_PHONE]",
    ),
)


def redact_pii(text: str) -> tuple[str, int]:
    """Return (redacted_text, redaction_count)."""
    count = 0
    out = text
    for pattern, replacement in _PATTERNS:
        out, n = pattern.subn(replacement, out)
        count += n
    return out, count
