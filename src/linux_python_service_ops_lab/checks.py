from __future__ import annotations

import tempfile
from dataclasses import dataclass
from pathlib import Path

from .config import Settings


@dataclass(frozen=True)
class ReadinessCheck:
    name: str
    ok: bool
    details: str


def check_data_dir(settings: Settings) -> ReadinessCheck:
    data_dir = Path(settings.data_dir)

    if not settings.require_writable_data_dir:
        return ReadinessCheck(
            name="data_dir",
            ok=True,
            details="writable data directory is not required in this environment",
        )

    if not data_dir.exists():
        return ReadinessCheck(name="data_dir", ok=False, details=f"{data_dir} does not exist")
    if not data_dir.is_dir():
        return ReadinessCheck(name="data_dir", ok=False, details=f"{data_dir} is not a directory")

    try:
        with tempfile.NamedTemporaryFile(prefix=".ready-", dir=data_dir, delete=True):
            pass
    except OSError as exc:
        return ReadinessCheck(
            name="data_dir",
            ok=False,
            details=f"{data_dir} is not writable: {exc}",
        )

    return ReadinessCheck(name="data_dir", ok=True, details=f"{data_dir} is writable")
