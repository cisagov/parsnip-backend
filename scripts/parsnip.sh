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

VENV="$ROOT_DIR/.venv"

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

ensure_venv() {
  if [ ! -d "$VENV" ]; then
    python3 -m venv "$VENV"
  fi

  # shellcheck disable=SC1091
  source "$VENV/bin/activate"
  pip install --upgrade pip >/dev/null
}

install_requirements() {
  ensure_venv
  pip install -r api/requirements.txt -r docs/requirements-docs.txt -r demo_tests/requirements.txt -r test/requirements.txt
}

start_backend_dev() {
  "${COMPOSE[@]}" -f docker-compose.yml up -d --build
  wait_for_api_health "http://localhost:5000"
  echo "Backend (dev) is running at http://localhost:5000"
}

start_backend_prod() {
  "${COMPOSE[@]}" -f docker-compose.yml -f docker-compose.prod.yml up -d --build
  wait_for_api_health "http://localhost:5000"
  echo "Backend (production-style) is running at http://localhost:5000"
}

stop_backend() {
  "${COMPOSE[@]}" -f docker-compose.yml -f docker-compose.prod.yml down -v
}

run_full_tests() {
  ./scripts/run-tests.sh
}

run_specific_test() {
  local node_id=${1:-}
  if [ -z "$node_id" ]; then
    echo "Usage: ./scripts/parsnip.sh test-one <pytest_node_id>" >&2
    exit 1
  fi

  start_backend_dev
  install_requirements
  # shellcheck disable=SC1091
  source "$VENV/bin/activate"
  pytest -q "$node_id"

  if [ "${KEEP_DOCKER:-0}" -ne 1 ]; then
    stop_backend
  fi
}

run_demo_plain() {
  ./scripts/run-demo.sh
}

run_demo_markdown() {
  ./scripts/run-demo-markdown.sh
}

run_docs_workbench() {
  ./scripts/run-docs-workbench.sh
}

run_docs_validate() {
  ./scripts/run-scalar-prefill-validation.sh
}

run_docs_audit() {
  ensure_venv
  # shellcheck disable=SC1091
  source "$VENV/bin/activate"
  PYTHONPATH=api "$VENV/bin/python" scripts/audit_openapi_consistency.py
}

build_docs() {
  ./scripts/build-scalar-docs.sh
}

list_tests() {
  install_requirements
  # shellcheck disable=SC1091
  source "$VENV/bin/activate"
  pytest --collect-only -q test
}

usage() {
  cat <<'EOF'
Parsnip unified command runner

Usage:
  ./scripts/parsnip.sh                # interactive menu
  ./scripts/parsnip.sh <command> [args]

Commands:
  menu                  Open interactive menu
  setup                 Install API/docs/demo/test dependencies into .venv
  backend-dev           Start backend using docker-compose.yml
  backend-prod          Start backend using docker-compose.yml + docker-compose.prod.yml
  backend-stop          Stop backend and remove containers/volumes
  test                  Run full pytest suite with Docker
  test-one <node_id>    Run a specific pytest test node
  test-list             List collected pytest node IDs
  demo                  Run classic demo transcript -> docs/demo-results.md
  demo-markdown         Run markdown-formatted full demo -> docs/demo-results-formatted.md
  docs                  Start docs stack (API + seeded examples + Scalar docs)
  docs-validate         Validate all Scalar prefilled examples against live API
  docs-audit            Audit OpenAPI for route/schema completeness
  docs-build            Build static Scalar docs site

Examples:
  ./scripts/parsnip.sh backend-prod
  ./scripts/parsnip.sh test-one test/schema/test_core_schema.py::test_api_contract
  ./scripts/parsnip.sh demo-markdown
  ./scripts/parsnip.sh docs
EOF
}

menu() {
  while true; do
    cat <<'EOF'

Parsnip Command Menu
  1) Setup local .venv dependencies
  2) Start backend (dev)
  3) Start backend (production-style)
  4) Stop backend
  5) Run full test suite
  6) List all pytest test node IDs
  7) Run one specific pytest test node
  8) Run demo transcript (plain)
 9) Run demo transcript (markdown-formatted)
10) Start docs stack (Scalar)
 11) Validate Scalar prefilled examples
 12) Audit OpenAPI consistency
 13) Build static docs (Scalar)
 14) Exit
EOF

    read -r -p "Select an option [1-14]: " choice
    case "$choice" in
      1) install_requirements ;;
      2) start_backend_dev ;;
      3) start_backend_prod ;;
      4) stop_backend ;;
      5) run_full_tests ;;
      6) list_tests ;;
      7)
        read -r -p "Enter pytest node ID: " node_id
        run_specific_test "$node_id"
        ;;
      8) run_demo_plain ;;
      9) run_demo_markdown ;;
      10) run_docs_workbench ;;
      11) run_docs_validate ;;
      12) run_docs_audit ;;
      13) build_docs ;;
      14) exit 0 ;;
      *) echo "Invalid choice: $choice" >&2 ;;
    esac
  done
}

main() {
  local cmd=${1:-menu}
  case "$cmd" in
    menu) menu ;;
    setup) install_requirements ;;
    backend-dev) start_backend_dev ;;
    backend-prod) start_backend_prod ;;
    backend-stop) stop_backend ;;
    test) run_full_tests ;;
    test-one)
      shift
      run_specific_test "${1:-}"
      ;;
    test-list) list_tests ;;
    demo) run_demo_plain ;;
    demo-markdown) run_demo_markdown ;;
    docs) run_docs_workbench ;;
    docs-validate) run_docs_validate ;;
    docs-audit) run_docs_audit ;;
    docs-build) build_docs ;;
    help|-h|--help) usage ;;
    *)
      echo "Unknown command: $cmd" >&2
      usage
      exit 1
      ;;
  esac
}

main "$@"
