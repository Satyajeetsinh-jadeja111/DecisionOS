"""Minimal safety boundary units (Batch 2; no DB, no network)."""

from __future__ import annotations

import pytest
from pydantic import BaseModel

from app.safety import (
    EgressNotAllowedError,
    ToolArgumentError,
    check_provider_allowed,
    redact_pii,
    sanitize_text,
    validate_tool_arguments,
)


def test_sanitize_strips_control_chars_but_keeps_text() -> None:
    raw = "12 Oak St\tunit 3\nprice \x00\x07 500000\x1f"
    out = sanitize_text(raw)
    assert "\x00" not in out and "\x07" not in out and "\x1f" not in out
    assert "12 Oak St\tunit 3\nprice" in out  # tab/newline + legit text preserved
    assert "500000" in out


def test_sanitize_caps_length() -> None:
    assert len(sanitize_text("a" * 100, max_chars=10)) == 10


def test_redact_pii_categories() -> None:
    text = "email a@b.com phone 415-555-1234 ssn 123-45-6789 card 4111 1111 1111 1111 ip 10.0.0.1"
    out, count = redact_pii(text)
    assert "a@b.com" not in out and "[REDACTED_EMAIL]" in out
    assert "123-45-6789" not in out and "[REDACTED_SSN]" in out
    assert "4111 1111 1111 1111" not in out and "[REDACTED_CARD]" in out
    assert "10.0.0.1" not in out and "[REDACTED_IP]" in out
    assert "[REDACTED_PHONE]" in out
    assert count >= 5


def test_redact_preserves_property_address() -> None:
    # The deliberate subject address is not a redacted category.
    out, count = redact_pii("Should I buy 12 Oak Street, Springfield?")
    assert out == "Should I buy 12 Oak Street, Springfield?"
    assert count == 0


def test_egress_allow_list() -> None:
    check_provider_allowed("gemini", ["fake", "gemini"])  # allowed → no raise
    with pytest.raises(EgressNotAllowedError):
        check_provider_allowed("evil", ["fake", "gemini"])


class _Args(BaseModel):
    query: str
    limit: int


def test_tool_arguments_valid_and_invalid() -> None:
    ok = validate_tool_arguments(_Args, {"query": "ownership", "limit": 5})
    assert ok.query == "ownership" and ok.limit == 5
    with pytest.raises(ToolArgumentError):
        validate_tool_arguments(_Args, {"query": "x"})  # missing limit → fail closed
