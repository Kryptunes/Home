#!/usr/bin/env bash
set -euo pipefail

REPO="${REPO:-$HOME/kxbrain}"
SRC="$REPO/docker/agent-terminal"
RUN_ROOT="${RUN_ROOT:-$HOME/docker/agent-terminal}"
ENV_FILE="$RUN_ROOT/.env"

usage() {
  cat <<'USAGE'
Usage: agent-terminal.sh <up|down|status|logs|password>

Manages the kxbrain browser terminal stack.
USAGE
}

ensure_runtime() {
  mkdir -p "$RUN_ROOT"
  rsync -a --delete --exclude='.env' "$SRC/" "$RUN_ROOT/"
  if [[ ! -f "$ENV_FILE" ]]; then
    password="$(openssl rand -base64 24 | tr -d '\n' | tr '/+' '_-' | cut -c1-24)"
    {
      echo "# Local only. Do not commit."
      echo "TTYD_CREDENTIAL=agent:${password}"
    } > "$ENV_FILE"
    chmod 600 "$ENV_FILE"
    echo "Created $ENV_FILE"
    echo "Username: agent"
    echo "Password: $password"
  fi
}

case "${1:-}" in
  up)
    ensure_runtime
    cd "$RUN_ROOT"
    docker compose up -d --build
    docker compose ps
    ;;
  down)
    cd "$RUN_ROOT"
    docker compose down
    ;;
  status)
    cd "$RUN_ROOT"
    docker compose ps
    ;;
  logs)
    cd "$RUN_ROOT"
    docker compose logs --tail=120 -f
    ;;
  password)
    if [[ ! -f "$ENV_FILE" ]]; then
      echo "No $ENV_FILE yet. Run: $0 up" >&2
      exit 1
    fi
    sed -n 's/^TTYD_CREDENTIAL=//p' "$ENV_FILE"
    ;;
  *)
    usage
    exit 2
    ;;
esac
