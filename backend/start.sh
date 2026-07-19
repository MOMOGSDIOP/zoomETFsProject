#!/usr/bin/env bash
set -euo pipefail

alembic -c backend/alembic.ini upgrade head
exec uvicorn backend.app.main:app --host 0.0.0.0 --port "${API_PORT:-8000}"
