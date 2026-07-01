#!/usr/bin/env bash
set -euo pipefail

credential="${TTYD_CREDENTIAL:-}"
if [[ -z "$credential" ]]; then
  echo "TTYD_CREDENTIAL must be set as username:password" >&2
  exit 1
fi

WORKDIR="${AGENT_WORKDIR:-/workspace/kxbrain-host/kxbrain}"
TMUX_CONF="$WORKDIR/tmux/tmux.conf"
TMUX_STATS="$WORKDIR/tmux/scripts/status-bar.sh"
SESSION="${TMUX_SESSION:-kxbrain}"

cat > /tmp/kxbrain-tmux-login.sh <<EOF
#!/usr/bin/env bash
cd "$WORKDIR"
if [[ -f "$TMUX_CONF" ]] && command -v tmux >/dev/null; then
  if ! tmux has-session -t "$SESSION" 2>/dev/null; then
    tmux -f "$TMUX_CONF" new-session -d -s "$SESSION" -c "$WORKDIR"
    tmux set-option -t "$SESSION" status-right "#(bash $TMUX_STATS)"
  fi
  exec tmux attach -t "$SESSION"
fi
exec bash -l
EOF
chmod +x /tmp/kxbrain-tmux-login.sh

exec ttyd \
  --port 7682 \
  --interface 0.0.0.0 \
  --credential "$credential" \
  --writable \
  /tmp/kxbrain-tmux-login.sh
