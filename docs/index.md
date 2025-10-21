# Parsnip Parser Backend API

A Flask-based REST API for managing protocol parser configurations, including enums, bitfields, objects, and switches. Built with PostgreSQL for data persistence and providing comprehensive CRUD operations with both global and configuration-scoped endpoints.

## Quick Start

### Using Docker Compose (Recommended)

- Start the services:
```
docker-compose up --build
```

- Services:
       - API: Flask application at `http://localhost:5000`
       - Database: PostgreSQL 16 at `localhost:5432`

- Verify the API is running:
```
curl http://localhost:5000/configurations
```

- Stop services:
```
docker-compose down
```

### Local Development Setup

- Install dependencies:
```
python3 -m venv venv
source venv/bin/activate
pip install -r api/requirements.txt
```

- Start PostgreSQL and update DB URI in `api/api.py` if needed
- Run the API:
```
cd api && python api.py
```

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

## Architecture Overview

Five blueprints by domain:

1. configurations
2. enums
3. bitfields
4. objects
5. switches

Global vs. configuration-scoped endpoints:

- Global: `/resource`
- Scoped: `/configurations/<parser_name>/resource`

## Docs and Reference

Docs quick start:

```
pip install -r requirements-docs.txt
PYTHONPATH=api mkdocs serve -f mkdocs.yml
```

