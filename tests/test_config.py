from __future__ import annotations

import pytest

from linux_python_service_ops_lab.config import ConfigurationError, Settings


def test_settings_from_environment(monkeypatch, tmp_path):
    monkeypatch.setenv("APP_NAME", " portfolio-service ")
    monkeypatch.setenv("APP_ENV", "demo")
    monkeypatch.setenv("APP_HOST", "127.0.0.1")
    monkeypatch.setenv("APP_PORT", "9090")
    monkeypatch.setenv("APP_LOG_LEVEL", "debug")
    monkeypatch.setenv("APP_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("APP_REQUIRE_WRITABLE_DATA_DIR", "yes")

    settings = Settings.from_env()

    assert settings.name == "portfolio-service"
    assert settings.environment == "demo"
    assert settings.port == 9090
    assert settings.log_level == "DEBUG"
    assert settings.data_dir == tmp_path
    assert settings.require_writable_data_dir is True


@pytest.mark.parametrize("value", ["0", "65536", "not-a-port"])
def test_invalid_port_is_rejected(monkeypatch, value):
    monkeypatch.setenv("APP_PORT", value)

    with pytest.raises(ConfigurationError):
        Settings.from_env()


def test_invalid_boolean_is_rejected(monkeypatch):
    monkeypatch.setenv("APP_REQUIRE_WRITABLE_DATA_DIR", "maybe")

    with pytest.raises(ConfigurationError):
        Settings.from_env()


def test_empty_service_name_is_rejected():
    with pytest.raises(ConfigurationError):
        Settings(name=" ")
