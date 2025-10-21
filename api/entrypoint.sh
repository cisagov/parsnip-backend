#!/bin/bash

# Wait for PostgreSQL to be ready
until pg_isready -h db -p 5432 -q; do
    echo "Waiting for the PostgreSQL database to start"
    sleep 1
done

# Start the API
python api.py