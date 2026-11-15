#!/bin/sh
set -e

echo "Applying database migrations..."
alembic upgrade head

echo "Seeding initial PostgreSQL data..."
python -m app.scripts.seed_postgres || true

echo "Starting FastAPI server on port ${PORT:-8000}..."
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"

