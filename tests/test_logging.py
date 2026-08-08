"""Structured JSON logging includes correlation ids (Track G2)."""

from __future__ import annotations

import json
import logging

from app.core.logging import JsonFormatter, request_id_var


def test_json_formatter_includes_correlation_ids() -> None:
    token = request_id_var.set("req-123")
    try:
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname=__file__,
            lineno=1,
            msg="hello world",
            args=(),
            exc_info=None,
        )
        line = JsonFormatter().format(record)
    finally:
        request_id_var.reset(token)

    payload = json.loads(line)
    assert payload["message"] == "hello world"
    assert payload["level"] == "INFO"
    assert payload["logger"] == "test"
    assert payload["request_id"] == "req-123"
    assert "timestamp" in payload


def test_eval_gate_placeholder_passes() -> None:
    from app.eval.harness import run

    assert run() == 0
