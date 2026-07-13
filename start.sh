#!/bin/bash
set -e

echo "Starting Engineering Colleges Backend..."

# Run migrations
if [ "$RUN_STARTUP_SCRIPTS" = "True" ]; then
  echo "Running database migrations..."
  python scripts/run_migrations.py
fi

# Optional: seed database
if [ "$SEED_DATABASE" = "True" ]; then
  echo "Seeding database..."
  python scripts/seed_database.py
fi

# Start the application
echo "Starting FastAPI server..."
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
