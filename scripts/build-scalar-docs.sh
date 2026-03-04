#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
cd "$ROOT_DIR"

VENV="${DOCS_WORKBENCH_VENV:-$ROOT_DIR/.venv}"
OPENAPI_FILE="${OPENAPI_FILE:-$ROOT_DIR/docs/openapi.json}"
OUTPUT_DIR="${SCALAR_DOCS_OUTPUT_DIR:-$ROOT_DIR/site}"
API_BASE_URL="${API_BASE_URL:-http://localhost:5000}"
RUNNER_URL="${RUNNER_URL:-http://127.0.0.1:8765}"

if [ ! -d "$VENV" ]; then
  echo "[scalar-docs-build] Creating venv: $VENV"
  python3 -m venv "$VENV"
fi

# shellcheck disable=SC1091
source "$VENV/bin/activate"

echo "[scalar-docs-build] Installing docs dependencies..."
pip install --upgrade pip
pip install -r api/requirements.txt -r docs/requirements-docs.txt

echo "[scalar-docs-build] Generating OpenAPI spec -> $OPENAPI_FILE"
PYTHONPATH=api "$VENV/bin/python" scripts/generate_openapi.py \
  --output "$OPENAPI_FILE" \
  --api-base-url "$API_BASE_URL"

echo "[scalar-docs-build] Building static site -> $OUTPUT_DIR"
PYTHONPATH=api "$VENV/bin/python" -m scalar_docs.build \
  --output "$OUTPUT_DIR" \
  --openapi "$OPENAPI_FILE" \
  --runner-url "$RUNNER_URL" \
  --api-base-url "$API_BASE_URL"

echo "[scalar-docs-build] Done"
echo "  Output: $OUTPUT_DIR"
echo "  Open with: python3 -m http.server --directory \"$OUTPUT_DIR\" 8000"

