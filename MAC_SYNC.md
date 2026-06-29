# MacBook folder mirror — kxbrain

Goal: same **architecture canon** on Mac without duplicating heavy build trees.

## What syncs to Mac

| What | Mac path | How |
|------|----------|-----|
| Architecture + guardrails | `~/kxbrain/` | `git clone` this repo |
| Obsidian vault (notes) | `~/Documents/Obsidian Vault/` or Obsidian vault path | **Obsidian Git** → `github.com/kxplorer/obsidian-vault` |
| Cursor rules | `~/.cursor/rules/` | Symlink or copy from `~/kxbrain/.cursor/rules/` |

## What stays on kxbrain only (access via Tailscale)

| What | kxbrain path | Mac access |
|------|--------------|------------|
| Remotion renders | `~/Documents/remotion-docker/` | `http://100.94.46.2:3020` studio |
| Docker stacks | `~/docker/` | SSH / Tailscale ports |
| Hermes state | `~/.hermes/` | Agents run on kxbrain |
| Ollama + WebUI | host + `~/Documents/ai-api-server/` | `http://100.94.46.2:3001` |

## One-time Mac setup

```bash
# 1) Architecture canon (lightweight)
git clone https://github.com/kxplorer/kxbrain.git ~/kxbrain

# 2) Cursor rules
mkdir -p ~/.cursor/rules
ln -sf ~/kxbrain/.cursor/rules/folder-guardrails.mdc ~/.cursor/rules/
ln -sf ~/kxbrain/.cursor/rules/obsidian-second-brain-kxbrain.mdc ~/.cursor/rules/

# 3) Vault — Obsidian Git plugin on Mac
#    Remote: https://github.com/kxplorer/obsidian-vault
#    Pull on Mac, push from kxbrain (kxbrain is source of truth for vault content)

# 4) Obsidian REST from Mac → kxbrain vault (read/write notes)
#    Settings: use https://100.94.46.2:27124 with OBSIDIAN_API_KEY from 1Password/.env
```

## kxbrain push vault (on Linux host)

```bash
bash ~/bin/kxbrain-obsidian-sync-setup.sh   # first time
cd ~/Documents/Obsidian\ Vault && git pull && git push
```

## Do not

- Clone full `remotion-docker/node_modules` to Mac
- Create a second `~/Documents/remotion-docker` on Mac unless you intend local renders
- Use deprecated Mac-only REST `100.127.131.69:27123` as write target
