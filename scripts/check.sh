#!/usr/bin/env bash
set -euo pipefail

SERVICE_NAME="${SERVICE_NAME:-portfolio-service}"
APP_HOST="${APP_HOST:-127.0.0.1}"
APP_PORT="${APP_PORT:-8080}"
HEALTH_URL="${HEALTH_URL:-http://${APP_HOST}:${APP_PORT}/health}"
MODE="${1:-check}"
DEMO_PID=""

cleanup() {
  if [[ -n "${DEMO_PID}" ]] && kill -0 "${DEMO_PID}" 2>/dev/null; then
    kill -TERM "${DEMO_PID}" 2>/dev/null || true
    wait "${DEMO_PID}" 2>/dev/null || true
  fi
}

trap cleanup EXIT INT TERM

http_health_check() {
  if command -v curl >/dev/null 2>&1; then
    curl -fsS "${HEALTH_URL}" >/dev/null
    return
  fi

  if command -v python3 >/dev/null 2>&1; then
    HEALTH_URL="${HEALTH_URL}" python3 - <<'PY'
import os
from urllib.request import urlopen

with urlopen(os.environ["HEALTH_URL"], timeout=2) as response:
    raise SystemExit(0 if response.status == 200 else 1)
PY
    return
  fi

  echo "Neither curl nor python3 is available for health check" >&2
  return 1
}

wait_for_health() {
  local attempt
  for ((attempt = 1; attempt <= 30; attempt++)); do
    if http_health_check; then
      return 0
    fi
    sleep 0.5
  done

  return 1
}

is_port_listening() {
  if command -v ss >/dev/null 2>&1; then
    ss -ltn | awk '{print $4}' | grep -Eq "(:|\\])${APP_PORT}$"
    return
  fi

  return 2
}

is_systemd_service_active() {
  if ! command -v systemctl >/dev/null 2>&1; then
    return 2
  fi

  if ! systemctl list-unit-files "${SERVICE_NAME}.service" >/dev/null 2>&1; then
    return 2
  fi

  systemctl is-active --quiet "${SERVICE_NAME}.service"
}

run_demo_service() {
  APP_NAME="${SERVICE_NAME}" \
    APP_ENV="demo" \
    APP_HOST="${APP_HOST}" \
    APP_PORT="${APP_PORT}" \
    APP_LOG_LEVEL="${APP_LOG_LEVEL:-INFO}" \
    APP_REQUIRE_WRITABLE_DATA_DIR="false" \
    python3 -m linux_python_service_ops_lab >/tmp/portfolio-service-demo.log 2>&1 &
  DEMO_PID="$!"
}

if [[ "${MODE}" == "--demo" ]]; then
  if ! command -v python3 >/dev/null 2>&1; then
    echo "python3 is required for demo mode" >&2
    exit 1
  fi

  run_demo_service
  wait_for_health

  echo "Service: demo process running"
  echo "Health: OK"
  if is_port_listening; then
    echo "Port: listening"
  else
    echo "Port: not checked"
  fi
  echo "Process: active"
  exit 0
fi

if is_systemd_service_active; then
  echo "Service: running"
else
  echo "Service: not installed or not running"
fi

if http_health_check; then
  echo "Health: OK"
else
  echo "Health: unavailable"
  exit 1
fi

if is_port_listening; then
  echo "Port: listening"
else
  echo "Port: not checked"
fi

if pgrep -af "${SERVICE_NAME}" >/dev/null 2>&1; then
  echo "Process: active"
else
  echo "Process: not found by pgrep"
fi
