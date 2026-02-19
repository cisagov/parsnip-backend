# Parsnip Backend API

Flask + PostgreSQL backend for protocol parser configurations. The API is mid-migration to a docx-aligned surface: parsers, configuration associations, enums, and enumvalues are docx-aligned; bitfields, objects, and switches still use legacy routes.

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

API demo run (exercise every endpoint):
```bash
./scripts/run-demo.sh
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

## Requirements
- Python 3.9+
- PostgreSQL 16
- Docker + Docker Compose for containerized runs
