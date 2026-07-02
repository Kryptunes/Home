"""Render a single EEVEE test frame for pipeline verification."""

from __future__ import annotations

from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "scenes" / "inimi_world_template.blend"
OUTPUT = ROOT / "renders" / "smoke_test.png"


def render_smoke(*, blend: Path = TEMPLATE, output: Path = OUTPUT) -> Path:
    if blend.exists():
        bpy.ops.wm.open_mainfile(filepath=str(blend))
    else:
        raise FileNotFoundError(f"missing blend: {blend}")

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 640
    scene.render.resolution_y = 360
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(output)
    output.parent.mkdir(parents=True, exist_ok=True)

    bpy.ops.render.render(write_still=True)
    print(f"rendered {output} ({output.stat().st_size} bytes)")
    return output


if __name__ == "__main__":
    render_smoke()
