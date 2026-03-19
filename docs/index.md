# Parsnip Backend API

Parsnip is a Flask + PostgreSQL backend for parser metadata and parser generation configuration.

Scope note:
- Enums, bitfields, objects, and switches expose `scope_id`.
- If `scope_id` is omitted on create/update, the API resolves a default `general` scope.

## Quickstart

Unified launcher:

```bash
./scripts/parsnip.sh
```

Direct commands:

```bash
./scripts/parsnip.sh backend-dev
./scripts/parsnip.sh backend-prod
./scripts/parsnip.sh demo
```

## Scalar Docs

Start local Scalar docs:

```bash
./scripts/parsnip.sh backend-dev
```

Open:
- `http://127.0.0.1:8000/`
- Scalar is the full docs surface (API reference + embedded guides in intro markdown).
- This mode starts from a clean local database and pre-seeds valid example records so `scope_id`-aware requests work in `Try it`.

Build static snapshot:

```bash
./scripts/build-scalar-docs.sh
```

Other verification helpers:

```bash
./scripts/run-tests.sh
./scripts/run-scalar-prefill-validation.sh
source .venv/bin/activate
PYTHONPATH=api .venv/bin/python scripts/audit_openapi_consistency.py
```

## API Basics

- Base URL: `http://localhost:5000`
- Health check: `GET /health`

```bash
curl http://localhost:5000/health
```

## Canonical References

- Request/response forms: `docs/reference/request-response-forms.md`
- API contract notes: `docs/reference/api-reference.md`
- Route index: `docs/reference/blueprints.md`
- Data model: `docs/reference/models.md`
- Validation: `docs/reference/validators.md`
