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

## Scalar Docs Workbench

```bash
./scripts/parsnip.sh docs
```

Includes:
- full endpoint demo suite
- every individual endpoint demo
- read-only smoke checks
- create/delete smoke checks
- docs-formatted full markdown demo report
- full pytest run
- every collected pytest node

Open:
- `http://127.0.0.1:8000/#testing-workbench`

## Static Docs Build

```bash
./scripts/parsnip.sh docs-build
```

Output:
- `site/`

## Latest Recorded Test Artifact

- `docs/test-results.md`
