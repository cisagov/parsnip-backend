#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
cd "$ROOT_DIR"

VENV="${DOCS_WORKBENCH_VENV:-$ROOT_DIR/.venv}"
OPENAPI_FILE="${OPENAPI_FILE:-$ROOT_DIR/docs/openapi.json}"
OUTPUT_DIR="${SCALAR_DOCS_OUTPUT_DIR:-$ROOT_DIR/site}"
API_BASE_URL="${API_BASE_URL:-http://localhost:5000}"
EXAMPLE_STATE_FILE="${EXAMPLE_STATE_FILE:-$ROOT_DIR/docs/openapi-example-state.json}"
export API_BASE_URL

if [ ! -d "$VENV" ]; then
  echo "[scalar-docs-build] Creating venv: $VENV"
  python3 -m venv "$VENV"
fi

# shellcheck disable=SC1091
source "$VENV/bin/activate"

echo "[scalar-docs-build] Installing docs dependencies..."
pip install --upgrade pip
pip install -r api/requirements.txt -r docs/requirements-docs.txt -r demo_tests/requirements.txt

echo "[scalar-docs-build] Generating OpenAPI spec -> $OPENAPI_FILE"
if python3 - <<'PY'
import os
import urllib.request

url = os.environ["API_BASE_URL"].rstrip("/") + "/health"
try:
    with urllib.request.urlopen(url, timeout=2) as resp:
        raise SystemExit(0 if resp.status == 200 else 1)
except Exception:
    raise SystemExit(1)
PY
then
  echo "[scalar-docs-build] API is reachable; generating sampled response schemas."
  PYTHONPATH=api "$VENV/bin/python" scripts/seed_scalar_examples.py \
    --base-url "$API_BASE_URL" \
    --output "$EXAMPLE_STATE_FILE"
  PYTHONPATH=api "$VENV/bin/python" scripts/generate_openapi.py \
    --output "$OPENAPI_FILE" \
    --api-base-url "$API_BASE_URL" \
    --examples-state "$EXAMPLE_STATE_FILE" \
    --sample-responses
else
  if [ -f "$OPENAPI_FILE" ]; then
    echo "[scalar-docs-build] API not reachable; reusing existing OpenAPI spec at $OPENAPI_FILE"
  else
    echo "[scalar-docs-build] API not reachable and no existing spec; generating fallback OpenAPI."
    PYTHONPATH=api "$VENV/bin/python" scripts/generate_openapi.py \
      --output "$OPENAPI_FILE" \
      --api-base-url "$API_BASE_URL"
  fi
fi

echo "[scalar-docs-build] Building static site -> $OUTPUT_DIR"
PYTHONPATH=api "$VENV/bin/python" -m scalar_docs.build \
  --output "$OUTPUT_DIR" \
  --openapi "$OPENAPI_FILE" \
  --api-base-url "$API_BASE_URL"

echo "[scalar-docs-build] Done"
echo "  Output: $OUTPUT_DIR"
echo "  Open with: python3 -m http.server --directory \"$OUTPUT_DIR\" 8000"
