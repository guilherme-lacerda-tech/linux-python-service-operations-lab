#!/usr/bin/env bash
set -euo pipefail

SERVICE_NAME="${SERVICE_NAME:-portfolio-service}"
APP_USER="${APP_USER:-appsvc}"
APP_GROUP="${APP_GROUP:-appsvc}"
APP_HOME="${APP_HOME:-/opt/portfolio-service}"
DATA_DIR="${DATA_DIR:-/var/lib/portfolio-service}"
ENV_DIR="${ENV_DIR:-/etc/portfolio-service}"
ENV_FILE="${ENV_FILE:-${ENV_DIR}/portfolio-service.env}"
SERVICE_FILE="${SERVICE_FILE:-/etc/systemd/system/${SERVICE_NAME}.service}"
PYTHON_BIN="${PYTHON_BIN:-python3}"
DRY_RUN="false"

for arg in "$@"; do
  case "${arg}" in
    --dry-run)
      DRY_RUN="true"
      ;;
    *)
      echo "Unknown argument: ${arg}" >&2
      exit 2
      ;;
  esac
done

run() {
  printf '+'
  printf ' %q' "$@"
  printf '\n'
  if [[ "${DRY_RUN}" == "false" ]]; then
    "$@"
  fi
}

require_linux_systemd() {
  if [[ "$(uname -s)" != "Linux" ]]; then
    echo "This installer is intended for Linux hosts only." >&2
    exit 1
  fi

  if ! command -v systemctl >/dev/null 2>&1; then
    echo "systemctl is required. Use local demo mode instead." >&2
    exit 1
  fi
}

require_root_for_real_install() {
  if [[ "${DRY_RUN}" == "false" ]] && [[ "${EUID}" -ne 0 ]]; then
    echo "Run with sudo or use --dry-run first." >&2
    exit 1
  fi
}

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

require_linux_systemd
require_root_for_real_install

if [[ ! -f "${REPO_ROOT}/pyproject.toml" ]]; then
  echo "pyproject.toml not found. Run this script from a cloned repository." >&2
  exit 1
fi

if ! getent group "${APP_GROUP}" >/dev/null 2>&1; then
  run groupadd --system "${APP_GROUP}"
fi

if ! id -u "${APP_USER}" >/dev/null 2>&1; then
  run useradd --system --gid "${APP_GROUP}" --home-dir "${APP_HOME}" --shell /usr/sbin/nologin "${APP_USER}"
fi

run install -d -o "${APP_USER}" -g "${APP_GROUP}" -m 0750 "${APP_HOME}"
run install -d -o "${APP_USER}" -g "${APP_GROUP}" -m 0750 "${DATA_DIR}"
run install -d -o root -g "${APP_GROUP}" -m 0750 "${ENV_DIR}"

if [[ ! -f "${ENV_FILE}" ]]; then
  run install -o root -g "${APP_GROUP}" -m 0640 \
    "${REPO_ROOT}/deploy/env/portfolio-service.env.example" "${ENV_FILE}"
else
  echo "Preserving existing environment file: ${ENV_FILE}"
fi

run "${PYTHON_BIN}" -m venv "${APP_HOME}/.venv"
run "${APP_HOME}/.venv/bin/python" -m pip install --upgrade pip
run "${APP_HOME}/.venv/bin/python" -m pip install "${REPO_ROOT}"
run chown -R "${APP_USER}:${APP_GROUP}" "${APP_HOME}"

run install -o root -g root -m 0644 \
  "${REPO_ROOT}/deploy/systemd/portfolio-service.service" "${SERVICE_FILE}"
run systemctl daemon-reload
run systemctl enable "${SERVICE_NAME}.service"
run systemctl restart "${SERVICE_NAME}.service"
run systemctl status "${SERVICE_NAME}.service" --no-pager
