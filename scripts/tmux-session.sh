#!/usr/bin/env bash
set -euo pipefail

REPO="${REPO:-$HOME/kxbrain}"
SESSION="${TMUX_SESSION:-kxbrain}"
TMUX_DIR="$REPO/tmux"
CONF="$TMUX_DIR/tmux.conf"

usage() {
  cat <<'USAGE'
Usage: tmux-session.sh <start|attach|status|kill|install-link>

Lightweight tmux session with CPU / RAM / disk status bar (~/kxbrain/tmux/).

  start       Create or attach to session "$TMUX_SESSION" (default: kxbrain)
  attach      Same as start
  status      List sessions
  kill        Kill session
  install-link  Symlink ~/.tmux.conf -> ~/kxbrain/tmux/tmux.conf
USAGE
}

install_link() {
  mkdir -p "$TMUX_DIR/scripts"
  chmod +x "$TMUX_DIR/scripts/status-bar.sh"
  ln -sfn "$CONF" "$HOME/.tmux.conf"
  echo "Linked ~/.tmux.conf -> $CONF"
}

ensure_tmux() {
  command -v tmux >/dev/null || { echo "Install tmux: sudo apt install tmux" >&2; exit 1; }
  install_link
}

start_session() {
  ensure_tmux
  if tmux has-session -t "$SESSION" 2>/dev/null; then
    exec tmux attach -t "$SESSION"
  fi
  tmux -f "$CONF" new-session -d -s "$SESSION" -c "$HOME"
  tmux -f "$CONF" set-option -t "$SESSION" status-right "#(bash $TMUX_DIR/scripts/status-bar.sh)"
  exec tmux attach -t "$SESSION"
}

case "${1:-start}" in
  start|attach) start_session ;;
  boot-start)
    ensure_tmux
    if tmux has-session -t "$SESSION" 2>/dev/null; then
      echo "Session $SESSION already running"
      exit 0
    fi
    tmux -f "$CONF" new-session -d -s "$SESSION" -c "$HOME"
    tmux -f "$CONF" set-option -t "$SESSION" status-right "#(bash $TMUX_DIR/scripts/status-bar.sh)"
    echo "Started detached session: $SESSION"
    ;;
  status) tmux list-sessions 2>/dev/null || echo "No tmux sessions" ;;
  kill) tmux kill-session -t "$SESSION" 2>/dev/null && echo "Killed $SESSION" || echo "No session $SESSION" ;;
  install-link) install_link ;;
  *) usage; exit 2 ;;
esac
