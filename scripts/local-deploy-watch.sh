#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
IMAGE="${BACKEND_IMAGE:-muuzii/interview-assessment:latest}"
INTERVAL="${DEPLOY_POLL_INTERVAL:-60}"
COMPOSE=(docker compose -f compose.yml -f compose.local-release.yml)
LAST=""

while true; do
  if docker pull -q "$IMAGE" >/dev/null 2>&1; then
    DIGEST="$(docker image inspect --format '{{index .RepoDigests 0}}' "$IMAGE" 2>/dev/null || true)"
    if [ -n "$DIGEST" ] && [ "$DIGEST" != "$LAST" ]; then
      echo "[$(date -Is)] new image $IMAGE ($DIGEST); updating stack"
      "${COMPOSE[@]}" up -d --wait
      "${COMPOSE[@]}" exec -T backend bash scripts/prestart.sh
      curl -fsS http://localhost:8000/api/v1/utils/health-check/ >/dev/null
      echo "[$(date -Is)] stack healthy"
      LAST="$DIGEST"
    fi
  else
    echo "[$(date -Is)] pull failed for $IMAGE; retrying" >&2
  fi
  if [ "${1:-}" = "--once" ]; then
    exit 0
  fi
  sleep "$INTERVAL"
done
