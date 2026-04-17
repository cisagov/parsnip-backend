#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
cd "$ROOT_DIR"

NO_SEED=0
for arg in "$@"; do
  if [ "$arg" = "--no-seed" ]; then
    NO_SEED=1
  fi
done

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
API_BASE_URL="${API_BASE_URL:-http://localhost:5000}"
export API_BASE_URL
OPENAPI_FILE="${OPENAPI_FILE:-$ROOT_DIR/docs/openapi.json}"
EXAMPLE_STATE_FILE="${EXAMPLE_STATE_FILE:-$ROOT_DIR/docs/openapi-example-state.json}"

DOCS_ORIGIN_1="http://127.0.0.1:${DOCS_PORT}"
DOCS_ORIGIN_2="http://localhost:${DOCS_PORT}"
EXTRA_CORS_ORIGINS="${EXTRA_CORS_ORIGINS:-http://localhost:4200}"
CORS_ORIGINS="${DOCS_ORIGIN_1},${DOCS_ORIGIN_2},${EXTRA_CORS_ORIGINS}"

VENV="${DOCS_WORKBENCH_VENV:-$ROOT_DIR/.venv}"
COMPOSE_OVERRIDE=$(mktemp "$ROOT_DIR/.docs-workbench.compose.override.XXXXXX.yml")

cleanup() {
  local exit_code=$?
  trap - EXIT INT TERM
  set +e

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
"${COMPOSE[@]}" -f docker-compose.yml -f docker-compose.prod.yml down -v >/dev/null 2>&1 || true
"${COMPOSE[@]}" -f docker-compose.yml -f "$COMPOSE_OVERRIDE" down -v >/dev/null 2>&1 || true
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
  echo "[scalar-docs] Creating venv: $VENV"
  python3 -m venv "$VENV"
fi

# shellcheck disable=SC1091
source "$VENV/bin/activate"

echo "[scalar-docs] Installing docs/demo/test dependencies..."
pip install --upgrade pip
pip install -r api/requirements.txt -r docs/requirements-docs.txt -r demo_tests/requirements.txt -r test/requirements.txt

if [ "$NO_SEED" -eq 0 ]; then
  echo "[scalar-docs] Preparing seeded example IDs for Scalar try-it defaults..."
  PYTHONPATH=api "$VENV/bin/python" scripts/seed_scalar_examples.py \
    --base-url "$API_BASE_URL" \
    --output "$EXAMPLE_STATE_FILE"
else
  echo "[scalar-docs] Skipping demo data seeding (--no-seed)"
fi

echo "[scalar-docs] Generating OpenAPI spec: ${OPENAPI_FILE}"
if [ "$NO_SEED" -eq 0 ]; then
  PYTHONPATH=api "$VENV/bin/python" scripts/generate_openapi.py \
    --output "$OPENAPI_FILE" \
    --api-base-url "$API_BASE_URL" \
    --examples-state "$EXAMPLE_STATE_FILE" \
    --sample-responses
else
  PYTHONPATH=api "$VENV/bin/python" scripts/generate_openapi.py \
    --output "$OPENAPI_FILE" \
    --api-base-url "$API_BASE_URL" \
    --sample-responses
fi

echo "[scalar-docs] Ready"
echo "  Docs (Scalar):   http://${DOCS_HOST}:${DOCS_PORT}/"
echo "  API:     ${API_BASE_URL}"
echo "  OpenAPI: ${OPENAPI_FILE}"
echo "  Example state: ${EXAMPLE_STATE_FILE}"
echo "[scalar-docs] Press Ctrl+C to stop everything."

PYTHONPATH=api "$VENV/bin/python" -m scalar_docs.server \
  --host "$DOCS_HOST" \
  --port "$DOCS_PORT" \
  --api-base-url "$API_BASE_URL" \
  --openapi "$OPENAPI_FILE"
