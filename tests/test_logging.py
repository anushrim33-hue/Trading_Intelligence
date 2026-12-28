"""Tests for structured logging configuration."""

from __future__ import annotations

import json
import logging

from app.core.logging import JsonLogFormatter, configure_logging, get_logger


def test_configure_logging_text_mode() -> None:
    logger = configure_logging(level="DEBUG", log_format="text")
    assert logger.name == "tis"
    assert logger.level == logging.DEBUG
    assert get_logger("health").name == "tis.health"


def test_json_log_formatter_emits_valid_json() -> None:
    formatter = JsonLogFormatter()
    record = logging.LogRecord(
        name="tis.test",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="phase 0 check",
        args=(),
        exc_info=None,
    )
    payload = json.loads(formatter.format(record))
    assert payload["level"] == "INFO"
    assert payload["logger"] == "tis.test"
    assert payload["message"] == "phase 0 check"
    assert "timestamp" in payload
