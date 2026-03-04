# Testing And Demo Runs

## Unified Entry Point

Use the single command launcher:

```bash
./scripts/parsnip.sh
```

Or call specific commands directly.

## Full Test Suite

```bash
./scripts/parsnip.sh test
```

This:
- starts Docker services
- ensures `.venv` exists
- installs test requirements
- runs full pytest
- shuts down Docker (unless `KEEP_DOCKER=1`)

Keep Docker up after tests:

```bash
KEEP_DOCKER=1 ./scripts/parsnip.sh test
```

## Specific Test Node

List collected node IDs:

```bash
./scripts/parsnip.sh test-list
```

Run one node:

```bash
./scripts/parsnip.sh test-one test/schema/test_core_schema.py::test_api_contract
```

## Demo Transcripts

Classic output (`docs/demo-results.md`):

```bash
./scripts/parsnip.sh demo
```

Markdown-formatted full output (`docs/demo-results-formatted.md`):

```bash
./scripts/parsnip.sh demo-markdown
```

## Docs Workbench

Start API + docs runner + MkDocs with one command:

```bash
./scripts/parsnip.sh docs
```

Then open:
- `http://127.0.0.1:8000/demo-workbench/`

The selector includes:
- full demo suite
- every endpoint demo
- smoke checks
- markdown-formatted full demo output
- full pytest run
- every collected pytest case

## Build Docs

```bash
./scripts/parsnip.sh docs-build
```

## Backend Lifecycle

Start backend dev mode:

```bash
./scripts/parsnip.sh backend-dev
```

Start backend production-style mode:

```bash
./scripts/parsnip.sh backend-prod
```

Stop backend:

```bash
./scripts/parsnip.sh backend-stop
```

## Latest Test Result Artifact

See `docs/test-results.md` for latest recorded full-suite output.
