# Testing and Demo Workflows

## Unified Launcher

```bash
./tooling/parsnip.sh
```

The launcher now exposes only:
- Dev Backend
- Production Backend
- Demo
- Exit

## Full Test Suite

```bash
./tooling/run-tests.sh
```

Behavior:
- starts Docker services
- ensures `.venv` exists
- installs test dependencies
- runs full `pytest`
- shuts down Docker unless `KEEP_DOCKER=1`

Keep Docker running:

```bash
KEEP_DOCKER=1 ./tooling/run-tests.sh
```

## Scalar Try-It Testing

```bash
./tooling/parsnip.sh backend-dev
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
./tooling/run-scalar-prefill-validation.sh
```

Executes every discovered API operation using the prefilled path/body defaults Scalar uses. Writes a markdown summary to `REPORT_FILE` (override with `REPORT_FILE=/tmp/report.md ./tooling/run-scalar-prefill-validation.sh`). The report is intentionally not committed.

## OpenAPI Consistency Audit

```bash
source .venv/bin/activate
PYTHONPATH=api .venv/bin/python tooling/audit_openapi_consistency.py
```

This checks:
- every Flask route/method exists in `docs/openapi.json`
- every operation includes `400/404/500` error schemas
- every non-`204` success response includes schema + example

## Static Docs Build

```bash
./tooling/build-scalar-docs.sh
```

Output:
- `site/`
