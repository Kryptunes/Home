#!/usr/bin/env bash
set -euo pipefail

credential="${TTYD_CREDENTIAL:-}"
if [[ -z "$credential" ]]; then
  echo "TTYD_CREDENTIAL must be set as username:password" >&2
  exit 1
fi

cd "${AGENT_WORKDIR:-/workspace/kxbrain-host/kxbrain}"

exec ttyd \
  --port 7682 \
  --interface 0.0.0.0 \
  --credential "$credential" \
  --writable \
  bash -lc 'cd "${AGENT_WORKDIR:-/workspace/kxbrain-host/kxbrain}" && exec bash -l'
