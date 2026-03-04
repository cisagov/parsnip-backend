# Parsnip Backend API

Parsnip is a Flask + PostgreSQL backend for protocol parser configurations and related metadata.

## Quickstart (One Command)

Run the unified launcher:

```bash
./scripts/parsnip.sh
```

This opens a menu where you can choose exactly what to run (backend, tests, demos, docs, specific test nodes, production-style mode).

## Common Commands

Start backend (dev):
```bash
./scripts/parsnip.sh backend-dev
```

Start backend (production-style):
```bash
./scripts/parsnip.sh backend-prod
```

Run full test suite:
```bash
./scripts/parsnip.sh test
```

Run one test node:
```bash
./scripts/parsnip.sh test-one test/schema/test_core_schema.py::test_api_contract
```

Run classic demo transcript:
```bash
./scripts/parsnip.sh demo
```

Run markdown-formatted full demo transcript:
```bash
./scripts/parsnip.sh demo-markdown
```

Start docs workbench:
```bash
./scripts/parsnip.sh docs
```

Build static docs:
```bash
./scripts/parsnip.sh docs-build
```

Stop backend:
```bash
./scripts/parsnip.sh backend-stop
```

## API Basics

Base URL:
- `http://localhost:5000`

Health check:
```bash
curl http://localhost:5000/health
```

## Canonical References

- Official API contract: `docs/reference/api-reference.md`
- Request/response forms: `docs/reference/request-response-forms.md`
- Interactive docs workbench: `docs/demo-workbench.md`
- Markdown demo output artifact: `docs/demo-results-formatted.md`
