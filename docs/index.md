# Parsnip Backend API

Parsnip is a Flask + PostgreSQL backend for parser metadata and parser generation configuration.

## Quickstart

Unified launcher:

```bash
./scripts/parsnip.sh
```

Direct commands:

```bash
./scripts/parsnip.sh backend-dev
./scripts/parsnip.sh backend-prod
./scripts/parsnip.sh backend-stop
./scripts/parsnip.sh test
./scripts/parsnip.sh test-list
./scripts/parsnip.sh test-one <pytest_node_id>
./scripts/parsnip.sh demo
./scripts/parsnip.sh demo-markdown
./scripts/parsnip.sh docs
./scripts/parsnip.sh docs-validate
./scripts/parsnip.sh docs-audit
./scripts/parsnip.sh docs-build
```

## Scalar Docs

Start local Scalar docs:

```bash
./scripts/parsnip.sh docs
```

Open:
- `http://127.0.0.1:8000/`
- Scalar is the full docs surface (API reference + embedded guides in intro markdown).

Build static snapshot:

```bash
./scripts/parsnip.sh docs-build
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
