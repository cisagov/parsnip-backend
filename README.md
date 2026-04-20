# Parsnip Backend API

Parsnip is a Flask + PostgreSQL backend for protocol parser configuration data, with:
- a full REST API
- a full pytest suite
- Scalar API documentation as the full docs surface

This repo is self-contained — `./tooling/parsnip.sh` handles local dev, docs, tests, and production entry points without needing anything outside this directory. It also slots in as a submodule of the `parsnip` superproject when you want to run it alongside the frontend and compiler.

Resource scoping note:
- Enums, bitfields, objects, and switches now use `scope_id`.
- If a request omits `scope_id`, the API resolves a default `general` scope automatically.

## One Command Entry Point

```bash
./tooling/parsnip.sh
```

This opens a simplified interactive menu with four choices:
- Dev Backend
- Production Backend
- Demo
- Exit

## Common Commands

```bash
./tooling/parsnip.sh backend-dev
./tooling/parsnip.sh backend-prod
./tooling/parsnip.sh demo
```

## Scalar Docs (Primary Docs System)

Start the dev workbench (recommended):

```bash
./tooling/parsnip.sh backend-dev
```

This command:
- starts Docker services (`api` + `db`) with docs-safe CORS
- resets the local Docker database volume so the docs workbench always uses the clean current schema
- waits for API health
- installs/updates Python dependencies in `.venv`
- seeds docs example data for valid Try-It defaults
- generates `docs/openapi.json`
- serves Scalar docs locally
- shuts down everything cleanly on `Ctrl+C`

This is the prefilled testing mode. It seeds valid example records so Scalar `Try it` requests already have working `scope_id`, parser, and association defaults.

Then open:
- `http://127.0.0.1:8000/` (full Scalar docs experience)
- Everything (reference + guides + testing instructions) is rendered in Scalar on this page.

Build static docs snapshot:

```bash
./tooling/build-scalar-docs.sh
```

Output is written to `site/`.

Validate all Scalar prefilled operations against a live API:

```bash
./tooling/run-scalar-prefill-validation.sh
```

Writes:
- `docs/scalar-prefill-validation.md`

Audit OpenAPI contract completeness against the Flask route map:

```bash
source .venv/bin/activate
PYTHONPATH=api .venv/bin/python tooling/audit_openapi_consistency.py
```

## Testing and Demo Artifacts

- Classic demo transcript: `docs/demo-results.md`
- Markdown-formatted full demo report: `docs/demo-results-formatted.md`
- Latest test output artifact: `docs/test-results.md`

Regenerate artifacts:

```bash
./tooling/parsnip.sh demo
./tooling/run-tests.sh
```

## Production Notes

- `backend-prod` uses `docker-compose.yml` + `docker-compose.prod.yml`.
- Production override removes API source bind mounts and enables restart policies.
- `backend-prod` does not seed Scalar example data or run the local Scalar server.
- Set environment values explicitly for production deployments (`DB_*`, `CORS_ORIGINS`, and related secrets/config).

## Repo Requirements

- Docker + Docker Compose (`docker compose` or `docker-compose`)
- Python 3.9+
