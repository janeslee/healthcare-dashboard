#!/bin/sh
# Container entrypoint: migrate, seed (idempotent), then serve.
# Extra arguments are passed to uvicorn (compose.override.yml adds --reload).
set -e

alembic upgrade head
python -m scripts.seed
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 "$@"
