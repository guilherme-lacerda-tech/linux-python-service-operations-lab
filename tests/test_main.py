from __future__ import annotations

from linux_python_service_ops_lab import __main__ as entrypoint


def test_main_runs_uvicorn_with_environment_settings(monkeypatch):
    calls = {}

    def fake_run(app, *, host, port, log_level, access_log):
        calls["app"] = app
        calls["host"] = host
        calls["port"] = port
        calls["log_level"] = log_level
        calls["access_log"] = access_log

    monkeypatch.setenv("APP_HOST", "127.0.0.1")
    monkeypatch.setenv("APP_PORT", "9090")
    monkeypatch.setenv("APP_LOG_LEVEL", "WARNING")
    monkeypatch.setattr(entrypoint.uvicorn, "run", fake_run)

    assert entrypoint.main() == 0
    assert calls["host"] == "127.0.0.1"
    assert calls["port"] == 9090
    assert calls["log_level"] == "warning"
    assert calls["access_log"] is False


def test_main_returns_error_for_invalid_configuration(monkeypatch, capsys):
    monkeypatch.setenv("APP_PORT", "invalid")

    assert entrypoint.main() == 2
    captured = capsys.readouterr()
    assert "configuration_error" in captured.err
