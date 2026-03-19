# Testing and Demo Workflows

## Unified Launcher

```bash
./scripts/parsnip.sh
```

The launcher now exposes only:
- Dev Backend
- Production Backend
- Demo
- Exit

## Full Test Suite

```bash
./scripts/run-tests.sh
```

Behavior:
- starts Docker services
- ensures `.venv` exists
- installs test dependencies
- runs full `pytest`
- shuts down Docker unless `KEEP_DOCKER=1`

Keep Docker running:

```bash
KEEP_DOCKER=1 ./scripts/run-tests.sh
```

## Demo Outputs

Refresh both demo artifacts:

```bash
./scripts/parsnip.sh demo
```

Artifacts:
- `docs/demo-results.md`
- `docs/demo-results-formatted.md`

## Scalar Try-It Testing

```bash
./scripts/parsnip.sh backend-dev
```

Includes:
- a clean local database seeded for docs testing
- prefilled path/body examples aligned to required fields
- seeded IDs and parser names for scoped/association endpoints
- scope-aware examples for enums, bitfields, objects, and switches using `scope_id`
- request/response testing directly inside Scalar UI

Open:
- `http://127.0.0.1:8000/`

## Scalar Prefill Validation Script

```bash
./scripts/run-scalar-prefill-validation.sh
```

This command executes every discovered API operation using the same prefilled path/body defaults used by Scalar and writes a report to:
- `docs/scalar-prefill-validation.md`

## OpenAPI Consistency Audit

```bash
source .venv/bin/activate
PYTHONPATH=api .venv/bin/python scripts/audit_openapi_consistency.py
```

This checks:
- every Flask route/method exists in `docs/openapi.json`
- every operation includes `400/404/500` error schemas
- every non-`204` success response includes schema + example

## Static Docs Build

```bash
./scripts/build-scalar-docs.sh
```

Output:
- `site/`

## Latest Recorded Test Artifact

- `docs/test-results.md`
