# Parsnip Backend API

Parsnip is a Flask + PostgreSQL backend for protocol parser configuration data, with:
- a full REST API
- a full pytest suite
- Scalar API documentation with an integrated test/demo workbench

## One Command Entry Point

```bash
./scripts/parsnip.sh
```

This opens an interactive menu that lets you run backend, tests, demos, and docs workflows.

## Common Commands

```bash
./scripts/parsnip.sh setup
./scripts/parsnip.sh backend-dev
./scripts/parsnip.sh backend-prod
./scripts/parsnip.sh backend-stop
./scripts/parsnip.sh test
./scripts/parsnip.sh test-list
./scripts/parsnip.sh test-one test/schema/test_core_schema.py::test_core_schema_tables_and_columns
./scripts/parsnip.sh demo
./scripts/parsnip.sh demo-markdown
./scripts/parsnip.sh docs
./scripts/parsnip.sh docs-build
```

## Scalar Docs (Primary Docs System)

Start full docs workbench stack (recommended):

```bash
./scripts/parsnip.sh docs
```

This command:
- starts Docker services (`api` + `db`) with docs-safe CORS
- waits for API health
- installs/updates Python dependencies in `.venv`
- generates `docs/openapi.json`
- starts the workbench runner service
- serves Scalar docs locally
- shuts down everything cleanly on `Ctrl+C`

Then open:
- `http://127.0.0.1:8000/` (docs home)
- `http://127.0.0.1:8000/reference` (Scalar API reference)
- `http://127.0.0.1:8000/workbench` (integrated demos + pytest)

Build static docs snapshot:

```bash
./scripts/parsnip.sh docs-build
```

Output is written to `site/`.

## Testing and Demo Artifacts

- Classic demo transcript: `docs/demo-results.md`
- Markdown-formatted full demo report: `docs/demo-results-formatted.md`
- Latest test output artifact: `docs/test-results.md`

Regenerate artifacts:

```bash
./scripts/parsnip.sh demo
./scripts/parsnip.sh demo-markdown
./scripts/parsnip.sh test
```

## Production Notes

- `backend-prod` uses `docker-compose.yml` + `docker-compose.prod.yml`.
- Production override removes API source bind mounts and enables restart policies.
- Set environment values explicitly for production deployments (`DB_*`, `CORS_ORIGINS`, and related secrets/config).

## Repo Requirements

- Docker + Docker Compose (`docker compose` or `docker-compose`)
- Python 3.9+

