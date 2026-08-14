from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_bash_scripts_use_safe_shell_options():
    for script in (ROOT / "scripts").glob("*.sh"):
        content = script.read_text(encoding="utf-8")
        assert "set -euo pipefail" in content
        assert "chmod 777" not in content


def test_bash_scripts_have_valid_syntax_when_bash_is_available():
    bash = shutil.which("bash")
    if bash is None:
        return

    for script in (ROOT / "scripts").glob("*.sh"):
        result = subprocess.run(
            [bash, "-n", str(script)],
            check=False,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, result.stderr


def test_systemd_unit_uses_least_privilege_directives():
    unit = (ROOT / "deploy" / "systemd" / "portfolio-service.service").read_text(
        encoding="utf-8"
    )

    expected_lines = [
        "User=appsvc",
        "Group=appsvc",
        "EnvironmentFile=/etc/portfolio-service/portfolio-service.env",
        "Restart=on-failure",
        "RestartSec=5",
        "NoNewPrivileges=true",
        "ProtectSystem=strict",
        "ProtectHome=true",
        "ReadWritePaths=/var/lib/portfolio-service",
    ]

    for line in expected_lines:
        assert line in unit


def test_environment_example_has_no_secret_values():
    env_file = (ROOT / "deploy" / "env" / "portfolio-service.env.example").read_text(
        encoding="utf-8"
    )

    forbidden_fragments = ["PASSWORD=", "TOKEN=", "SECRET=", "API_KEY="]
    for fragment in forbidden_fragments:
        assert fragment not in env_file
