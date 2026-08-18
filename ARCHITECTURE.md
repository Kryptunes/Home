# kxbrain Host Architecture — Filesystem Canon

**Aligned with:** Obsidian vault Johnny Decimal (`99_System/VAULT_ORGANIZATION.md`)  
**Production guide:** `60-69 Projects - Builds/kxbrain Architecture - Production Guide` (vault)  
**Host:** kxbrain / kxplorer · Tailscale `100.94.46.2`

This repo is the **machine-side map**. The vault is the **knowledge-side map**. Same JD logic, different roots.

---

## Principle: One canonical path per service

| Rule | Why |
|------|-----|
| No parallel project roots | Agents duplicate stacks (`remotion-docker` + `ai-api-server/remotion`) |
| No new top-level dirs under `$HOME` without updating this file | Sprawl |
| Vault notes → Obsidian JD folders only | `AGENTS.md` stale-path list |
| Code/builds → paths below only | Predictable automation |
| Renders/assets → declared output dirs only | Remotion/Hermes know where to write |

---

## Host filesystem map (kxbrain)

```
$HOME/
├── Documents/
│   ├── Obsidian Vault/          # CANON vault (JD) — sync via Obsidian Git → Mac
│   ├── remotion-docker/         # CANON Remotion studio + renders (port 3020)
│   ├── blender/                 # Inimi World 3D scenes (EEVEE + Mixamo)
│   │   └── inimi-world/         # scenes, characters, renders — see ~/bin/blender-*.sh
│   └── ai-api-server/           # Ollama WebUI stack, unified API — NOT a second Remotion root
├── docker/                      # Long-running compose stacks
│   ├── hermes/
│   ├── omniroute/               # OmniRoute AI gateway (dashboard+API :20128) — live Hermes router
│   ├── free-llm-gateway/        # STOPPED 2026-08-16; files kept as archive only
│   ├── kryptune-french-coach/   # source/ + data/ + docker-compose
│   ├── web-terminal/            # nginx TLS + terminal dashboard
│   └── litellm/                 # LiteLLM compose (stopped; aliases live in free-llm-gateway)
├── comfy/                       # ComfyUI install (do not reorganize)
├── .hermes/                     # Hermes agent state (profiles, skills, cron) — do not reorganize
├── bin/                         # Host scripts (obsidian-kxbrain.sh, install, sync)
├── kxbrain/                     # THIS REPO — architecture canon + guard scripts (git → Mac)
├── kxhome-dell-ubuntu/          # ARCHIVE reference from old machine — read-only
└── backups/                     # Install/migration logs, installers, archives
```

### Dead / deprecated host paths (do not create)

| Path | Use instead |
|------|-------------|
| `~/Documents/ai-api-server/remotion/` (real dir) | `~/Documents/remotion-docker/` (symlink OK) |
| `~/infrastructure/*` | `~/docker/<stack>/` |
| `~/projects/`, `~/apps/` at home root | `~/Documents/` or `~/docker/` |
| Literal `${HOME}/` directories | **Bug artifact** — run `scripts/clean-literal-home-dirs.sh` |
| `~/kxhome-dell-ubuntu/` (writes) | Archive only |

---

## Vault JD ↔ host mapping

| Vault range | Host counterpart |
|-------------|------------------|
| `00_Inbox/` | — (notes only) |
| `10-19 Office Work/` | — |
| `20-29 KrypTunes/` | Strategy/docs; code refs in `22 Platform/` |
| `30-39 Personal/`, `36 Plans/` | — |
| `40-49 Resources/` | — |
| `50-59 Investing/` | — |
| `60-69 Projects - Builds/` | **Build roots** — see table below |
| `70-79 Content Library/` | Scripts/assets metadata (not render output) |
| `80-89 Family - Medical/` | — |
| `99_System/` | Cursor/Codex/Hermes session logs |

### `60-69 Projects - Builds/` → host paths

| Vault folder | Canonical host path |
|--------------|---------------------|
| `63 AI Video Pipeline/` | `~/Documents/remotion-docker/`, `~/Documents/blender/inimi-world/` |
| `62 n8n Workflows/` | VPS `100.91.134.38` (not local duplicate) |
| `64 kshome Setup/` | `~/bin/`, `~/.hermes/`, this repo |
| `67 French Language Coach/` | `~/docker/kryptune-french-coach/` |
| `68 Deployment - VPS/` | VPS + `~/docker/hermes/` |
| `69 LiteLLM Hermes Router/` | archive — superseded by OmniRoute |
| `69 OmniRoute Hermes Gateway/` | `~/docker/omniroute/` |

---

## Remotion — allowed folders only

**Single root:** `~/Documents/remotion-docker/`

| Path | Created by | Allowed |
|------|------------|---------|
| `output/` | `render.mjs`, `render-worker.mjs` | ✅ MP4 renders only |
| `public/projects/<slug>/` | ingest scripts, manual assets | ✅ one folder per video slug |
| `public/assets/{images,audio,videos}/` | `scripts/ingest-ai-assets.js` | ✅ AI ingest only |
| `src/data/projects/<slug>.json` | ingest / editor | ✅ one JSON per composition |
| `incoming-ai/` | manual staging for ingest | ✅ |
| `node_modules/`, `.git/` | npm / git | ✅ |
| `${HOME}/` | **PAI/Claude bug** (unexpanded variable) | ❌ delete |
| `backups/`, `.venv/`, duplicate `public/storyboards/` | old cleanups | ❌ |
| New top-level dirs (`experiments/`, `tmp/`, etc.) | agents | ❌ use `incoming-ai/` or ask |

**Render API:** port `3030` · Hermes output staging: `/opt/data/assets/youtube/` inside container (maps from `.hermes`).

**Why folders keep appearing:**
1. **Ingest scripts** call `mkdirSync(..., { recursive: true })` for each new video slug under `public/projects/<slug>/`.
2. **Hermes Vini cron** generates videos → pending output paths under `/opt/remotion-output/` (Docker volume).
3. **AI agents** ran `mkdir -p ${HOME}/.claude/...` **without shell expansion**, creating a literal folder named `${HOME}` in 9+ repos (fixed by cleanup script + guardrails).
4. **Duplicate stack** at `ai-api-server/remotion/` confuses agents into creating parallel `output/`, `node_modules/`, `${HOME}/`.

---

## Services (ports)

See vault **kxbrain Architecture - Production Guide** for the full port map. Key: OmniRoute `20128`, Obsidian `27124`, WebUI `3001`, Remotion Studio `3020`, Render API `3030`, Hermes `8642`/`9120`. Do not bind Free LLM Gateway `:4000`.

Hermes LLM: Hexa defaults to OmniRoute `hermes-auto` (fallback `hermes-critical`). Vini defaults to OmniRoute `claude/claude-sonnet-5` on Claude Pro OAuth (`consultant.khalid@gmail.com`, plan `claude_pro`); fallback is OmniRoute `hermes-critical` then `opencode-go/deepseek-v4-pro`. Safa uses `hermes-economy`. Do not use Anthropic Console API, OmniRoute Cloud Sync, or Free LLM Gateway `:4000`. Vault SoT: `60-69 Projects - Builds/69 OmniRoute Hermes Gateway/OmniRoute Gateway - Hub.md`.

---

## MacBook mirror

Clone this repo on Mac: `~/kxbrain`  
Vault on Mac: Obsidian Git plugin → `github.com/kxplorer/obsidian-vault`  
Do **not** mirror full `~/Documents/remotion-docker` to Mac unless doing local renders — use Tailscale to kxbrain for renders.

See `MAC_SYNC.md`.
