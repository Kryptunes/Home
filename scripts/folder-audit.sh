#!/usr/bin/env bash
# Audit kxbrain filesystem for sprawl. Exit 1 if issues found.
set -euo pipefail

HOME="${HOME:-/home/kxplorer}"
ISSUES=0

warn() { echo "⚠️  $*"; ISSUES=$((ISSUES + 1)); }
ok()   { echo "✅ $*"; }

echo "=== kxbrain folder audit ==="
echo "Host: $(hostname) · HOME=$HOME"
echo

# 1) Literal ${HOME} directories (PAI/Claude bug)
while IFS= read -r -d '' d; do
  warn "Literal \\\${HOME} directory: $d"
  echo "     Fix: bash ~/kxbrain/scripts/clean-literal-home-dirs.sh"
done < <(find "$HOME" -maxdepth 6 -type d -name '${HOME}' -print0 2>/dev/null)

# 2) Duplicate Remotion root (real directory, not symlink)
if [[ -d "$HOME/Documents/ai-api-server/remotion" && ! -L "$HOME/Documents/ai-api-server/remotion" ]]; then
  warn "Legacy duplicate Remotion stack: ~/Documents/ai-api-server/remotion/"
  echo "     Canon: ~/Documents/remotion-docker/ only"
fi

# 3) Unexpected home-root directories
ALLOWED='^(Documents|docker|bin|backups|kxbrain|kxhome-dell-ubuntu|comfy|Downloads|Music|Pictures|Public|Templates|Videos|snap|\.[a-zA-Z0-9_.-]+)$'
for entry in "$HOME"/*; do
  base=$(basename "$entry")
  if [[ ! "$base" =~ $ALLOWED ]]; then
    warn "Unexpected top-level home directory: ~/$base"
  fi
done

# 4) Remotion sprawl under canonical root
REMOTION="$HOME/Documents/remotion-docker"
if [[ -d "$REMOTION" ]]; then
  for extra in backups .venv vesper-backup experiments tmp scratch; do
    [[ -d "$REMOTION/$extra" ]] && warn "Remotion junk dir: remotion-docker/$extra/"
  done
  if [[ -d "$REMOTION/public/storyboards" ]]; then
    warn "Duplicate storyboards in public/ — use src/data/storyboards/"
  fi
  ok "Remotion root present: $REMOTION"
else
  warn "Missing canonical Remotion root: $REMOTION"
fi

# 5) Vault PARA zombies
VAULT="$HOME/Documents/Obsidian Vault"
if [[ -d "$VAULT" ]]; then
  for zombie in "01_Projects" "02_Areas" "20-29 KrypTunes/23 AI Video - YouTube" "70-79 Content Library/YouTube"; do
    [[ -e "$VAULT/$zombie" ]] && warn "Stale vault path exists: $zombie"
  done
  ok "Vault present: $VAULT"
fi

echo
if [[ $ISSUES -eq 0 ]]; then
  ok "No issues found."
  exit 0
fi
echo "Found $ISSUES issue(s). See ARCHITECTURE.md for canon paths."
exit 1
