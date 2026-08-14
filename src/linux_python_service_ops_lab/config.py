from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


class ConfigurationError(ValueError):
    """Raised when environment-based service configuration is invalid."""


_TRUE_VALUES = {"1", "true", "yes", "on"}
_FALSE_VALUES = {"0", "false", "no", "off"}
_LOG_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}


def _read_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default

    normalized = raw.strip().lower()
    if normalized in _TRUE_VALUES:
        return True
    if normalized in _FALSE_VALUES:
        return False
    raise ConfigurationError(f"{name} must be one of true/false, yes/no, on/off or 1/0")


def _read_port(name: str, default: int) -> int:
    raw = os.getenv(name, str(default)).strip()
    try:
        value = int(raw)
    except ValueError as exc:
        raise ConfigurationError(f"{name} must be an integer") from exc

    if not 1 <= value <= 65535:
        raise ConfigurationError(f"{name} must be between 1 and 65535")
    return value


@dataclass(frozen=True)
class Settings:
    name: str = "portfolio-service"
    environment: str = "local"
    host: str = "127.0.0.1"
    port: int = 8080
    log_level: str = "INFO"
    data_dir: Path | str = Path(".local-data")
    require_writable_data_dir: bool = False

    def __post_init__(self) -> None:
        name = self.name.strip()
        environment = self.environment.strip()
        host = self.host.strip()
        log_level = self.log_level.strip().upper()
        data_dir = Path(self.data_dir)

        if not name:
            raise ConfigurationError("APP_NAME cannot be empty")
        if not environment:
            raise ConfigurationError("APP_ENV cannot be empty")
        if not host:
            raise ConfigurationError("APP_HOST cannot be empty")
        if not 1 <= int(self.port) <= 65535:
            raise ConfigurationError("APP_PORT must be between 1 and 65535")
        if log_level not in _LOG_LEVELS:
            raise ConfigurationError(f"APP_LOG_LEVEL must be one of {sorted(_LOG_LEVELS)}")

        object.__setattr__(self, "name", name)
        object.__setattr__(self, "environment", environment)
        object.__setattr__(self, "host", host)
        object.__setattr__(self, "port", int(self.port))
        object.__setattr__(self, "log_level", log_level)
        object.__setattr__(self, "data_dir", data_dir)

    @classmethod
    def from_env(cls) -> Settings:
        return cls(
            name=os.getenv("APP_NAME", "portfolio-service"),
            environment=os.getenv("APP_ENV", "local"),
            host=os.getenv("APP_HOST", "127.0.0.1"),
            port=_read_port("APP_PORT", 8080),
            log_level=os.getenv("APP_LOG_LEVEL", "INFO"),
            data_dir=os.getenv("APP_DATA_DIR", ".local-data"),
            require_writable_data_dir=_read_bool("APP_REQUIRE_WRITABLE_DATA_DIR", False),
        )
