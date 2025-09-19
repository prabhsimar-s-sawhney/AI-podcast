#!/bin/bash
set -e

echo "📦 Loading VITE_* env vars from .env.local..."
build_args=()
while IFS='=' read -r key val; do
  [[ "$key" == VITE_* ]] && build_args+=(--build-arg "$key=$val")
done < <(grep -v '^\s*#' website/.env.local)

NO_CACHE=""
[[ "$1" == "no-cache" ]] && NO_CACHE="--no-cache"

echo "🔁 Rebuilding containers for local development..."
docker compose build $NO_CACHE "${build_args[@]}"
docker compose up -d

echo "🏃 Running database migrations..."
docker compose exec fastapi_backend alembic upgrade head

echo "✅ Local deployment complete!"
echo "→ React Frontend: http://localhost:8080"
echo "→ FastAPI Backend: http://localhost:8000/docs"
echo "📜 To view logs: docker compose logs -f"