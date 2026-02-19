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

"${COMPOSE[@]}" -f docker-compose.yml down -v >/dev/null 2>&1 || true
"${COMPOSE[@]}" -f docker-compose.yml up -d --build

# Wait for API health before running demo
python3 - <<'PY'
import time
import urllib.request

url = "http://localhost:5000/health"
for _ in range(60):
    try:
        with urllib.request.urlopen(url, timeout=1) as resp:
            if resp.status == 200:
                raise SystemExit(0)
    except Exception:
        time.sleep(1)
raise SystemExit("API did not become healthy within 60 seconds")
PY

VENV="$ROOT_DIR/.venv-demo"
if [ -d "$VENV" ] && [ ! -w "$VENV" ]; then
  echo "Venv $VENV is not writable; using $ROOT_DIR/.venv-demo-local instead"
  VENV="$ROOT_DIR/.venv-demo-local"
fi

if [ ! -d "$VENV" ]; then
  python3 -m venv "$VENV"
fi

# shellcheck disable=SC1091
source "$VENV/bin/activate"
pip install --upgrade pip
pip install -r demo_tests/requirements.txt

OUTPUT_FILE="${DEMO_OUTPUT_FILE:-docs/demo-results.md}"
mkdir -p "$(dirname "$OUTPUT_FILE")"

python3 -m demo_tests.run_all | tee "$OUTPUT_FILE"

if [ "${KEEP_DOCKER:-0}" -ne 1 ]; then
  "${COMPOSE[@]}" -f docker-compose.yml down -v
fi
