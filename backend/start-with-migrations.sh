#!/bin/sh
# Starts the public demo (see render.yaml). Kubernetes and Docker Compose run the migrations in a
# separate container, but free hosting has only this one.
set -e # stop when the migrations fail

alembic upgrade head

# exec: uvicorn replaces this script, so it receives the stop signal directly.
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
