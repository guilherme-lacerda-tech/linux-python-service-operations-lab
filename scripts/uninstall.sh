#!/usr/bin/env bash
set -euo pipefail

SERVICE_NAME="${SERVICE_NAME:-portfolio-service}"
APP_HOME="${APP_HOME:-/opt/portfolio-service}"
DATA_DIR="${DATA_DIR:-/var/lib/portfolio-service}"
ENV_DIR="${ENV_DIR:-/etc/portfolio-service}"
SERVICE_FILE="${SERVICE_FILE:-/etc/systemd/system/${SERVICE_NAME}.service}"
DRY_RUN="false"
PURGE_DATA="false"

for arg in "$@"; do
  case "${arg}" in
    --dry-run)
      DRY_RUN="true"
      ;;
    --purge-data)
      PURGE_DATA="true"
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

if [[ "$(uname -s)" != "Linux" ]]; then
  echo "This uninstaller is intended for Linux hosts only." >&2
  exit 1
fi

if [[ "${DRY_RUN}" == "false" ]] && [[ "${EUID}" -ne 0 ]]; then
  echo "Run with sudo or use --dry-run first." >&2
  exit 1
fi

if command -v systemctl >/dev/null 2>&1; then
  run systemctl stop "${SERVICE_NAME}.service" || true
  run systemctl disable "${SERVICE_NAME}.service" || true
fi

if [[ -f "${SERVICE_FILE}" ]]; then
  run rm -f -- "${SERVICE_FILE}"
fi

if command -v systemctl >/dev/null 2>&1; then
  run systemctl daemon-reload
fi

if [[ -d "${APP_HOME}" ]]; then
  run rm -rf -- "${APP_HOME}"
fi

if [[ "${PURGE_DATA}" == "true" ]] && [[ -d "${DATA_DIR}" ]]; then
  run rm -rf -- "${DATA_DIR}"
else
  echo "Preserving data directory: ${DATA_DIR}"
fi

echo "Preserving environment directory by default: ${ENV_DIR}"
