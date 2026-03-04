# Parsnip Backend API

Parsnip is a Flask + PostgreSQL backend for protocol parser configurations, with a full REST API, pytest suite, and MkDocs site.

## One Command Entry Point

After cloning the repo, run:

```bash
./scripts/parsnip.sh
```

This opens an interactive menu so you can choose exactly what to run:
- backend (dev)
- backend (production-style)
- full tests
- one specific pytest test
- demo transcript (plain)
- demo transcript (markdown-formatted)
- docs workbench (API + runner + docs site)
- docs build

## Fast Start Paths

### Start backend for development
```bash
./scripts/parsnip.sh backend-dev
```

### Start backend for production-style deployment
```bash
./scripts/parsnip.sh backend-prod
```

### Run all tests
```bash
./scripts/parsnip.sh test
```

### Run one specific test
```bash
./scripts/parsnip.sh test-one test/schema/test_core_schema.py::test_api_contract
```

### Run demo output (classic transcript)
```bash
./scripts/parsnip.sh demo
```

### Run demo output (markdown-formatted full report)
```bash
./scripts/parsnip.sh demo-markdown
```

### Start docs workbench (recommended docs mode)
```bash
./scripts/parsnip.sh docs
```

Open:
- `http://127.0.0.1:8000/demo-workbench/`

### Build static docs
```bash
./scripts/parsnip.sh docs-build
```

### Stop backend
```bash
./scripts/parsnip.sh backend-stop
```

## Command Reference

Print help:

```bash
./scripts/parsnip.sh --help
```

Supported commands:
- `menu`
- `setup`
- `backend-dev`
- `backend-prod`
- `backend-stop`
- `test`
- `test-list`
- `test-one <pytest_node_id>`
- `demo`
- `demo-markdown`
- `docs`
- `docs-build`

## Production-Style Notes

`backend-prod` uses:
- `docker-compose.yml`
- `docker-compose.prod.yml`

The production override removes source bind mounts from the API container and enables container restart policies.

For deployment environments, set environment values explicitly (for example DB credentials and allowed CORS origins) before running production commands.

## Key Documentation

- Main docs page: `docs/index.md`
- Official API contract: `docs/reference/api-reference.md`
- Request/response forms: `docs/reference/request-response-forms.md`
- Interactive workbench: `docs/demo-workbench.md`
- Markdown demo results artifact: `docs/demo-results-formatted.md`

## Requirements

- Docker + Docker Compose
- Python 3.9+
