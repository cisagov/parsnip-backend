# Parsnip Parser Backend API

A Flask-based REST API for managing protocol parser configurations, including enums, bitfields, objects, and switches. Built with PostgreSQL for data persistence and providing comprehensive CRUD operations with both global and configuration-scoped endpoints.

See docs/index.md for more (served via MkDocs).

## Quick Start

### Docker Compose (Standalone)

From `parsnip-backend/`:

1. **Start the services:**
   ```
   docker compose up --build
   ```

   This starts:
   - **API**: Flask application at `http://localhost:5000`
   - **Database**: PostgreSQL 16 at `localhost:5432`

2. **Verify the API is running:**
   ```
   curl http://localhost:5000/configurations
   ```

3. **Stop services:**
   ```
   docker compose down
   ```

### Docker Compose (Root-level)

From the repository root, run the full stack (frontend + backend + database):

```
docker compose up --build
```

### Local Development Setup

1. **Install dependencies:**
   ```
   python3 -m venv venv
   source venv/bin/activate
   pip install -r api/requirements.txt
   ```

2. **Start PostgreSQL:**
   - Ensure PostgreSQL is running locally
   - Update database URI in `api/api.py` if needed (default: `postgresql://user:password@localhost/mydb`)

3. **Run the API:**
   ```
   cd api
   python api.py
   ```

## Requirements

- Python 3.9+
- PostgreSQL 16
- Docker and Docker Compose (for containerized deployment)

Core dependencies: Flask 2.3.3, Flask-SQLAlchemy 3.0.5, Flask-CORS 4.0.0, psycopg2-binary 2.9.7

## Basic Usage

### Create a Configuration

```
curl -X POST http://localhost:5000/configurations \
  -H "Content-Type: application/json" \
  -d '{
    "parser_name": "http",
    "entry_point": "parse_http",
    "uses_tcp_ip": true,
    "uses_udp": false,
    "uses_layer_2": false,
    "scope": ["web"],
    "short_description": "HTTP protocol parser",
    "long_description": "Parses HTTP request and response messages"
  }'
```

### Create an Enum

```
curl -X POST http://localhost:5000/configurations/http/enums \
  -H "Content-Type: application/json" \
  -d '{
    "name": "HttpMethod",
    "reference": "RFC 7231",
    "size": 8
  }'
```

### Get All Configurations

```
curl http://localhost:5000/configurations
```

### Export All Data

```
curl http://localhost:5000/export_data -o data.zip
```

## Project Structure

```
backend/
├── api/
│   ├── api.py                    # Main Flask application
│   ├── blueprints/               # API route handlers
│   ├── models/                   # SQLAlchemy data models
│   ├── validators.py             # Input validation
│   └── requirements.txt          # Python dependencies
├── test/                         # pytest test suite
├── docs/                         # Auto-generated reference only (mkdocs)
│   ├── requirements-docs.txt     # Python dependencies for mkdocs
│   └── reference/                # mkdocstrings stubs for code reference
├── docker-compose.yml            # Docker services configuration
└── README.md                     # This file
```

## Testing

**Prerequisites**: Docker services must be running (`docker compose up -d`)

```
# Run all tests
pytest test/ -v

# Run specific test categories
pytest test/availability/ -v
pytest test/roundtrip/ -v
```

Testing details live alongside tests and in code docstrings.

## Documentation

Full documentation lives at docs/index.md and is served using MkDocs.

Serve locally from backend/:

```
pip install -r requirements-docs.txt
mkdocs serve -f mkdocs.yml
```

Reference (auto-generated from docstrings):
- Models: docs/reference/models.md
- Blueprints: docs/reference/blueprints.md
- Validators: docs/reference/validators.md

## Architecture Overview

The API is organized into five main blueprints, each managing a specific domain:

1. **configurations**: Parser configurations, port tuples, and user types
2. **enums**: Enumeration types and their values
3. **bitfields**: Bitfield structures and their fields
4. **objects**: Protocol objects, fields, and dependencies
5. **switches**: Switch statements with dependencies and options

The API provides two endpoint patterns:
- **Global**: `/resource` - Access resources across all configurations
- **Configuration-scoped**: `/configurations/<parser_name>/resource` - Access resources within a specific configuration

## License

See repository root for license information.
