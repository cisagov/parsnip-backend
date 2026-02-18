#!/bin/bash
set -e

cd /api

# Wait for PostgreSQL to be ready
until pg_isready -h db -p 5432 -q; do
    echo "Waiting for the PostgreSQL database to start"
    sleep 1
done

# Run migrations if any exist
if compgen -G "/api/migrations/versions/*.py" > /dev/null; then
    alembic -c /api/alembic.ini upgrade head
else
    echo "No Alembic migrations found, skipping upgrade"
fi

# Start the API
exec python /api/api.py
