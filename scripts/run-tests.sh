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

VENV="$ROOT_DIR/.venv-test"
if [ -d "$VENV" ] && [ ! -w "$VENV" ]; then
  echo "Venv $VENV is not writable; using $ROOT_DIR/.venv-test-local instead"
  VENV="$ROOT_DIR/.venv-test-local"
fi

if [ ! -d "$VENV" ]; then
  python3 -m venv "$VENV"
fi

# shellcheck disable=SC1091
source "$VENV/bin/activate"
pip install --upgrade pip
pip install -r test/requirements.txt

pytest

if [ "${KEEP_DOCKER:-0}" -ne 1 ]; then
  "${COMPOSE[@]}" -f docker-compose.yml down -v
fi
