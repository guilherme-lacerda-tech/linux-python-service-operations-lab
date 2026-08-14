from __future__ import annotations

from fastapi.testclient import TestClient

from linux_python_service_ops_lab.app import create_app
from linux_python_service_ops_lab.config import Settings


def test_health_endpoint_reports_service_status(tmp_path):
    settings = Settings(name="portfolio-service", environment="test", data_dir=tmp_path)
    client = TestClient(create_app(settings))

    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "portfolio-service"
    assert body["environment"] == "test"
    assert body["uptime_seconds"] >= 0


def test_ready_endpoint_passes_when_data_dir_is_writable(tmp_path):
    settings = Settings(
        name="portfolio-service",
        environment="test",
        data_dir=tmp_path,
        require_writable_data_dir=True,
    )
    client = TestClient(create_app(settings))

    response = client.get("/ready")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ready"
    assert body["checks"][0]["ok"] is True


def test_ready_endpoint_fails_when_required_data_dir_is_missing(tmp_path):
    missing_dir = tmp_path / "missing"
    settings = Settings(
        name="portfolio-service",
        environment="test",
        data_dir=missing_dir,
        require_writable_data_dir=True,
    )
    client = TestClient(create_app(settings))

    response = client.get("/ready")

    assert response.status_code == 503
    body = response.json()
    assert body["status"] == "not_ready"
    assert body["checks"][0]["ok"] is False
