# Testing and Demo Workflows

## Unified Launcher

```bash
./scripts/parsnip.sh
```

## Full Test Suite

```bash
./scripts/parsnip.sh test
```

Behavior:
- starts Docker services
- ensures `.venv` exists
- installs test dependencies
- runs full `pytest`
- shuts down Docker unless `KEEP_DOCKER=1`

Keep Docker running:

```bash
KEEP_DOCKER=1 ./scripts/parsnip.sh test
```

## Single Test

List all node IDs:

```bash
./scripts/parsnip.sh test-list
```

Run one:

```bash
./scripts/parsnip.sh test-one test/schema/test_core_schema.py::test_core_schema_tables_and_columns
```

## Demo Outputs

Classic transcript:

```bash
./scripts/parsnip.sh demo
```

Markdown-formatted full transcript:

```bash
./scripts/parsnip.sh demo-markdown
```

Artifacts:
- `docs/demo-results.md`
- `docs/demo-results-formatted.md`

## Scalar Try-It Testing

```bash
./scripts/parsnip.sh docs
```

Includes:
- prefilled path/body examples aligned to required fields
- seeded IDs and parser names for scoped/association endpoints
- request/response testing directly inside Scalar UI

Open:
- `http://127.0.0.1:8000/`

## Scalar Prefill Validation Script

```bash
./scripts/parsnip.sh docs-validate
```

This command executes every discovered API operation using the same prefilled path/body defaults used by Scalar and writes a report to:
- `docs/scalar-prefill-validation.md`

## OpenAPI Consistency Audit

```bash
./scripts/parsnip.sh docs-audit
```

This checks:
- every Flask route/method exists in `docs/openapi.json`
- every operation includes `400/404/500` error schemas
- every non-`204` success response includes schema + example

## Static Docs Build

```bash
./scripts/parsnip.sh docs-build
```

Output:
- `site/`

## Latest Recorded Test Artifact

- `docs/test-results.md`
