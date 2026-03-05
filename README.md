# Parsnip Backend API

Parsnip is a Flask + PostgreSQL backend for protocol parser configuration data, with:
- a full REST API
- a full pytest suite
- Scalar API documentation as the full docs surface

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
./scripts/parsnip.sh docs-validate
./scripts/parsnip.sh docs-audit
./scripts/parsnip.sh docs-build
```

## Scalar Docs (Primary Docs System)

Start full docs stack (recommended):

```bash
./scripts/parsnip.sh docs
```

This command:
- starts Docker services (`api` + `db`) with docs-safe CORS
- waits for API health
- installs/updates Python dependencies in `.venv`
- seeds docs example data for valid Try-It defaults
- generates `docs/openapi.json`
- serves Scalar docs locally
- shuts down everything cleanly on `Ctrl+C`

Then open:
- `http://127.0.0.1:8000/` (full Scalar docs experience)
- Everything (reference + guides + testing instructions) is rendered in Scalar on this page.

Build static docs snapshot:

```bash
./scripts/parsnip.sh docs-build
```

Output is written to `site/`.

Validate all Scalar prefilled operations against a live API:

```bash
./scripts/parsnip.sh docs-validate
```

Writes:
- `docs/scalar-prefill-validation.md`

Audit OpenAPI contract completeness against the Flask route map:

```bash
./scripts/parsnip.sh docs-audit
```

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
