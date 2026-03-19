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

API_BASE_URL="${API_BASE_URL:-http://localhost:5000}"
VENV="${VENV:-$ROOT_DIR/.venv}"
REPORT_FILE="${REPORT_FILE:-$ROOT_DIR/docs/scalar-prefill-validation.md}"
export API_BASE_URL

cleanup() {
  if [ "${KEEP_DOCKER:-0}" -ne 1 ]; then
    "${COMPOSE[@]}" -f docker-compose.yml down -v >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT INT TERM

echo "[scalar-validate] Starting Docker services..."
"${COMPOSE[@]}" -f docker-compose.yml down -v >/dev/null 2>&1 || true
"${COMPOSE[@]}" -f docker-compose.yml up -d --build

echo "[scalar-validate] Waiting for API health..."
python3 - <<'PY'
import os
import time
import urllib.request

url = os.environ["API_BASE_URL"].rstrip("/") + "/health"
for _ in range(120):
    try:
        with urllib.request.urlopen(url, timeout=2) as resp:
            if resp.status == 200:
                raise SystemExit(0)
    except Exception:
        time.sleep(1)
raise SystemExit(f"API did not become healthy: {url}")
PY

if [ ! -d "$VENV" ]; then
  python3 -m venv "$VENV"
fi

# shellcheck disable=SC1091
source "$VENV/bin/activate"
pip install --upgrade pip >/dev/null
pip install -r api/requirements.txt -r demo_tests/requirements.txt -r test/requirements.txt >/dev/null

echo "[scalar-validate] Running validation..."
PYTHONPATH=api "$VENV/bin/python" scripts/validate_scalar_prefills.py \
  --base-url "$API_BASE_URL" \
  --report "$REPORT_FILE"

echo "[scalar-validate] Done"
echo "  Report: $REPORT_FILE"
