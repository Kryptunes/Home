# Inimi World — Blender + Mixamo (kxbrain)

Host project root: `~/Documents/blender/inimi-world/`

## Install

```bash
bash ~/bin/blender-setup-kxbrain.sh
```

Installs Blender 5.x (apt), bootstraps `scenes/inimi_world_template.blend`, runs EEVEE smoke test.

## Mixamo workflow

1. Log in at https://www.mixamo.com (Adobe account).
2. Pick characters for **Ini** (girl) and **Imis** (toddler boy).
3. Download FBX — 30 fps, T-pose for characters; animations separate.
4. Save to `~/Documents/blender/inimi-world/characters/` or `animations/`.
5. Import:

```bash
bash ~/bin/blender-mixamo-import.sh characters/Amy.fbx --save
```

## Render

```bash
bash ~/bin/blender-test-render.sh          # smoke PNG
bash ~/bin/blender-render.sh               # frame 1 from template
bash ~/bin/blender-render.sh scenes/foo.blend renders/out_ animation
```

## Paths

| Path | Purpose |
|------|---------|
| `scenes/` | `.blend` scene files |
| `characters/` | Mixamo character FBX |
| `animations/` | Mixamo animation FBX |
| `renders/` | PNG/sequence output |
| `scripts/` | bpy automation (canonical copy in `kxbrain/templates/blender-inimi-world/scripts/`) |

Canon: Obsidian `70-79 Content Library/Kids-Channel/Inimi-World-Production-Plan.md`
