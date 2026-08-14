from __future__ import annotations

import json
import logging

from linux_python_service_ops_lab.config import Settings
from linux_python_service_ops_lab.logging_config import configure_logging


def test_structured_logging_includes_service_context(capsys):
    settings = Settings(name="portfolio-service", environment="test")
    configure_logging(settings)

    logging.getLogger("test").info("hello", extra={"event": "demo.event"})

    captured = capsys.readouterr()
    payload = json.loads(captured.err)
    assert payload["service"] == "portfolio-service"
    assert payload["environment"] == "test"
    assert payload["event"] == "demo.event"
    assert payload["message"] == "hello"
