# Parsnip Backend API

Flask + PostgreSQL backend for protocol parser configurations. The API is docx-aligned across parsers, configuration associations, enums, bitfields, objects, switches, and dependencies.

## Quick Start (Docker Compose)
```bash
docker compose up --build
```

Verify:
```bash
curl http://localhost:5000/health
```

Stop:
```bash
docker compose down -v
```

## Local Development
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r api/requirements.txt
```

Set `DATABASE_URL` (default points at the Docker DB), then:
```bash
cd api
python api.py
```

## Testing
Recommended one-command run:
```bash
./scripts/run-tests.sh
```

Details and manual steps live in `docs/testing.md`.

API demo run (docx endpoints):
```bash
./scripts/run-demo.sh
```
This prints every request/response, verifies changes with follow-up GETs, and
captures output to `docs/demo-results.md` by default. Override the output path:
```bash
DEMO_OUTPUT_FILE=docs/demo-results.txt ./scripts/run-demo.sh
```

Run a single endpoint demo (examples):
```bash
ls demo_tests/endpoint_*.py
python3 -m demo_tests.endpoint_parsers_root
BASE_URL=http://localhost:5000 python3 -m demo_tests.endpoint_enums_root
```

## Documentation
- Setup and usage: `docs/index.md`
- API endpoints: `docs/reference/blueprints.md`
- Data model: `docs/reference/models.md`
- Validation rules: `docs/reference/validators.md`

Serve docs locally:
```bash
pip install -r docs/requirements-docs.txt
PYTHONPATH=api mkdocs serve -f mkdocs.yml
```

Run docs + API + workbench runner together:
```bash
./scripts/run-docs-workbench.sh
```

## Requirements
- Python 3.9+
- PostgreSQL 16
- Docker + Docker Compose for containerized runs
