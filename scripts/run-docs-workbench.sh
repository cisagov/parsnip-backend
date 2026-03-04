#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
cd "$ROOT_DIR"

if command -v docker-compose >/dev/null 2>&1; then
  COMPOSE=(docker-compose)
elif command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
  COMPOSE=(docker compose)
else
  echo "Docker Compose is required (docker-compose or docker compose)." >&2
  exit 1
fi

DOCS_HOST="${DOCS_HOST:-127.0.0.1}"
DOCS_PORT="${DOCS_PORT:-8000}"
RUNNER_HOST="${RUNNER_HOST:-127.0.0.1}"
RUNNER_PORT="${RUNNER_PORT:-8765}"
API_BASE_URL="${API_BASE_URL:-http://localhost:5000}"
export API_BASE_URL
OPENAPI_FILE="${OPENAPI_FILE:-$ROOT_DIR/docs/openapi.json}"

DOCS_ORIGIN_1="http://127.0.0.1:${DOCS_PORT}"
DOCS_ORIGIN_2="http://localhost:${DOCS_PORT}"
EXTRA_CORS_ORIGINS="${EXTRA_CORS_ORIGINS:-http://localhost:4200}"
CORS_ORIGINS="${DOCS_ORIGIN_1},${DOCS_ORIGIN_2},${EXTRA_CORS_ORIGINS}"

VENV="${DOCS_WORKBENCH_VENV:-$ROOT_DIR/.venv}"
COMPOSE_OVERRIDE=$(mktemp "$ROOT_DIR/.docs-workbench.compose.override.XXXXXX.yml")
RUNNER_PID=""

cleanup() {
  local exit_code=$?
  trap - EXIT INT TERM
  set +e

  if [ -n "$RUNNER_PID" ] && kill -0 "$RUNNER_PID" >/dev/null 2>&1; then
    kill "$RUNNER_PID" >/dev/null 2>&1 || true
    wait "$RUNNER_PID" >/dev/null 2>&1 || true
  fi

  "${COMPOSE[@]}" -f docker-compose.yml -f "$COMPOSE_OVERRIDE" down -v >/dev/null 2>&1 || true
  rm -f "$COMPOSE_OVERRIDE" >/dev/null 2>&1 || true

  exit "$exit_code"
}

trap cleanup EXIT INT TERM

cat > "$COMPOSE_OVERRIDE" <<EOF
services:
  api:
    environment:
      CORS_ORIGINS: "${CORS_ORIGINS}"
EOF

echo "[scalar-docs] Starting Docker services..."
"${COMPOSE[@]}" -f docker-compose.yml -f "$COMPOSE_OVERRIDE" up -d --build

echo "[scalar-docs] Waiting for API health: ${API_BASE_URL}/health"
python3 - <<'PY'
import os
import time
import urllib.request

url = os.environ["API_BASE_URL"].rstrip("/") + "/health"
for _ in range(90):
    try:
        with urllib.request.urlopen(url, timeout=2) as resp:
            if resp.status == 200:
                raise SystemExit(0)
    except Exception:
        time.sleep(1)
raise SystemExit(f"API did not become healthy within timeout: {url}")
PY

if [ ! -d "$VENV" ]; then
  echo "[docs-workbench] Creating venv: $VENV"
  python3 -m venv "$VENV"
fi

# shellcheck disable=SC1091
source "$VENV/bin/activate"

echo "[scalar-docs] Installing docs/demo/test dependencies..."
pip install --upgrade pip
pip install -r api/requirements.txt -r docs/requirements-docs.txt -r demo_tests/requirements.txt -r test/requirements.txt

echo "[scalar-docs] Generating OpenAPI spec: ${OPENAPI_FILE}"
PYTHONPATH=api "$VENV/bin/python" scripts/generate_openapi.py \
  --output "$OPENAPI_FILE" \
  --api-base-url "$API_BASE_URL"

echo "[scalar-docs] Starting local runner at http://${RUNNER_HOST}:${RUNNER_PORT}"
PYTHONPATH=api "$VENV/bin/python" scripts/docs_workbench_runner.py \
  --host "$RUNNER_HOST" \
  --port "$RUNNER_PORT" \
  --base-url "$API_BASE_URL" \
  > /tmp/parsnip-scalar-docs-runner.log 2>&1 &
RUNNER_PID=$!

RUNNER_URL="http://${RUNNER_HOST}:${RUNNER_PORT}"
export RUNNER_URL

echo "[scalar-docs] Waiting for runner health: ${RUNNER_URL}/health"
python3 - <<'PY'
import os
import time
import urllib.request

url = os.environ["RUNNER_URL"].rstrip("/") + "/health"
for _ in range(60):
    try:
        with urllib.request.urlopen(url, timeout=2) as resp:
            if resp.status == 200:
                raise SystemExit(0)
    except Exception:
        time.sleep(1)
raise SystemExit(f"Runner did not become healthy within timeout: {url}")
PY

echo "[scalar-docs] Ready"
echo "  Docs (Scalar):   http://${DOCS_HOST}:${DOCS_PORT}/"
echo "  API Reference:   http://${DOCS_HOST}:${DOCS_PORT}/#api-reference"
echo "  Workbench:       http://${DOCS_HOST}:${DOCS_PORT}/#testing-workbench"
echo "  Runner:  ${RUNNER_URL}"
echo "  API:     ${API_BASE_URL}"
echo "  Runner log: /tmp/parsnip-scalar-docs-runner.log"
echo "[scalar-docs] Press Ctrl+C to stop everything."

PYTHONPATH=api "$VENV/bin/python" -m scalar_docs.server \
  --host "$DOCS_HOST" \
  --port "$DOCS_PORT" \
  --runner-url "$RUNNER_URL" \
  --api-base-url "$API_BASE_URL" \
  --openapi "$OPENAPI_FILE"
