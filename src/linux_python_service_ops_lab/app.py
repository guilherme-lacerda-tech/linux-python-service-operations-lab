from __future__ import annotations

import logging
import time
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Response

from .checks import check_data_dir
from .config import Settings
from .logging_config import configure_logging

logger = logging.getLogger("portfolio_service")


def _uptime_seconds(started_at: float) -> float:
    return round(time.monotonic() - started_at, 3)


def create_app(settings: Settings | None = None) -> FastAPI:
    resolved_settings = settings or Settings.from_env()
    configure_logging(resolved_settings)

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        logger.info("service starting", extra={"event": "service.start"})
        yield
        logger.info("service stopping", extra={"event": "service.stop"})

    app = FastAPI(
        title="Linux Python Service Operations Lab",
        version="0.1.0",
        lifespan=lifespan,
    )
    app.state.settings = resolved_settings
    app.state.started_at = time.monotonic()

    @app.get("/")
    def root() -> dict[str, str]:
        return {
            "service": resolved_settings.name,
            "health": "/health",
            "ready": "/ready",
            "docs": "/docs",
        }

    @app.get("/health")
    def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "service": resolved_settings.name,
            "environment": resolved_settings.environment,
            "uptime_seconds": _uptime_seconds(app.state.started_at),
        }

    @app.get("/ready")
    def ready(response: Response) -> dict[str, Any]:
        data_dir = check_data_dir(resolved_settings)
        checks = [data_dir]
        ready_status = all(check.ok for check in checks)

        if not ready_status:
            response.status_code = 503

        return {
            "status": "ready" if ready_status else "not_ready",
            "service": resolved_settings.name,
            "checks": [
                {"name": check.name, "ok": check.ok, "details": check.details}
                for check in checks
            ],
        }

    return app


app = create_app()
