# Parsnip Backend API

Parsnip is a Flask + PostgreSQL backend for building protocol parser configurations and related metadata. The API is docx-aligned across parsers, configuration associations, enums, bitfields, objects, switches, and dependencies.

**What you get**
- Docker-first setup with automatic Alembic migrations at container start
- A REST API for parsers, configurations, enums/values, bitfields/fields, objects/fields, inputs, conditionals, switches, and dependencies
- A full pytest integration suite run via Docker Compose

**Quick Start (Docker Compose)**
```bash
docker compose up --build
```

**Verify the API**
```bash
curl http://localhost:5000/health
```

**Stop services**
```bash
docker compose down -v
```

**Local Development (without Docker)**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r api/requirements.txt
```

Set `DATABASE_URL` to point at a running Postgres instance, then:
```bash
cd api
python api.py
```

**Configuration**
- `DATABASE_URL` (default: `postgresql://user:password@db:5432/mydb`)
- `CORS_ORIGINS` (default: `http://localhost:4200`)

**Migrations**
Docker runs migrations automatically on boot via `api/entrypoint.sh`. To run manually:
```bash
cd api
alembic -c alembic.ini upgrade head
```

**API Access**
- Base URL: `http://localhost:5000`
- Index: `GET /`
- Health: `GET /health`

**API Reference**
See `docs/reference/api-reference.md` for the full canonical route, request, and response contract.

**Request/Response Forms**
See `docs/reference/request-response-forms.md` for copy-friendly JSON request/response payload forms.

**Interactive Demo + Docs (one command)**
```bash
./scripts/run-docs-workbench.sh
```

Open `http://127.0.0.1:8000/demo-workbench/` to run every demo endpoint and every pytest case from the docs UI.

**Manual Docs Site**
```bash
pip install -r docs/requirements-docs.txt
PYTHONPATH=api mkdocs serve -f mkdocs.yml
```
