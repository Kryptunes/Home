#!/usr/bin/env bash
# Remove accidental literal '${HOME}' directories (unexpanded env var bug).
# Safe: only removes dirs literally named '${HOME}', typically containing .claude/PAI copies.
set -euo pipefail

HOME="${HOME:-/home/kxplorer}"
DRY_RUN=1

if [[ "${1:-}" == "--apply" ]]; then
  DRY_RUN=0
  echo "=== APPLY MODE — deleting literal \\\${HOME} directories ==="
else
  echo "=== DRY RUN — pass --apply to delete ==="
fi

count=0
while IFS= read -r -d '' d; do
  size=$(du -sh "$d" 2>/dev/null | cut -f1)
  echo "Found: $d ($size)"
  if [[ $DRY_RUN -eq 0 ]]; then
    rm -rf "$d"
    echo "  deleted"
  fi
  count=$((count + 1))
done < <(find "$HOME" -maxdepth 6 -type d -name '${HOME}' -print0 2>/dev/null)

if [[ $count -eq 0 ]]; then
  echo "No literal \\\${HOME} directories found."
else
  echo "Total: $count"
  [[ $DRY_RUN -eq 1 ]] && echo "Re-run: bash $0 --apply"
fi
