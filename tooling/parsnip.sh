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

wait_for_api_health() {
  local base_url=${1:-http://localhost:5000}
  python3 - "$base_url" <<'PY'
import sys
import time
import urllib.request

base_url = sys.argv[1].rstrip("/")
url = base_url + "/health"
for _ in range(120):
    try:
        with urllib.request.urlopen(url, timeout=2) as resp:
            if resp.status == 200:
                raise SystemExit(0)
    except Exception:
        time.sleep(1)
raise SystemExit(f"API did not become healthy: {url}")
PY
}

start_backend_dev() {
  local no_seed=${1:-}
  if [ "$no_seed" = "--no-seed" ]; then
    ./tooling/run-docs-workbench.sh --no-seed
  else
    ./tooling/run-docs-workbench.sh
  fi
}

start_backend_prod() {
  "${COMPOSE[@]}" -f docker-compose.yml -f docker-compose.prod.yml up -d --build
  wait_for_api_health "http://localhost:5000"
  echo "Production-style backend is running at http://localhost:5000"
  echo "Seeded Scalar example data is not loaded in this mode."
  echo "Stop it with: ${COMPOSE[*]} -f docker-compose.yml -f docker-compose.prod.yml down -v"
}

run_demo() {
  ./tooling/run-demo.sh
  ./tooling/run-demo-markdown.sh
  echo "Demo artifacts refreshed:"
  echo "  docs/demo-results.md"
  echo "  docs/demo-results-formatted.md"
}

usage() {
  cat <<'EOF'
Parsnip launcher

Usage:
  ./tooling/parsnip.sh                          # interactive menu
  ./tooling/parsnip.sh <command> [options]

Commands:
  menu                  Open interactive menu
  backend-dev           Start the dev workbench (API + Scalar docs + seeded examples)
  backend-prod          Start the production-style backend (API only, no seeded docs data)
  demo                  Refresh both demo artifacts
  help                  Show this message

Options:
  --no-seed             Skip seeding demo data into the database (backend-dev only)

Examples:
  ./tooling/parsnip.sh backend-dev
  ./tooling/parsnip.sh backend-dev --no-seed
  ./tooling/parsnip.sh backend-prod
  ./tooling/parsnip.sh demo
EOF
}

menu() {
  while true; do
    cat <<'EOF'

Parsnip Command Menu
  1) Start Dev Backend (API + Scalar docs + seeded examples)
  2) Start Dev Backend (API + Scalar docs, no seeded examples)
  3) Start Production Backend (API only)
  4) Run Demo Artifacts
  5) Exit
EOF

    read -r -p "Select an option [1-5]: " choice
    case "$choice" in
      1) start_backend_dev ;;
      2) start_backend_dev --no-seed ;;
      3) start_backend_prod ;;
      4) run_demo ;;
      5) exit 0 ;;
      *) echo "Invalid choice: $choice" >&2 ;;
    esac
  done
}

main() {
  local cmd=${1:-menu}
  local no_seed=""
  for arg in "$@"; do
    if [ "$arg" = "--no-seed" ]; then
      no_seed="--no-seed"
    fi
  done

  case "$cmd" in
    menu) menu ;;
    backend-dev) start_backend_dev "$no_seed" ;;
    backend-prod) start_backend_prod ;;
    demo) run_demo ;;
    help|-h|--help) usage ;;
    *)
      echo "Unknown command: $cmd" >&2
      usage
      exit 1
      ;;
  esac
}

main "$@"
