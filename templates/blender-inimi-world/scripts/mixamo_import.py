"""Import Mixamo FBX with kxbrain defaults and optional toon materials."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"


def _load_toon_shader():
    spec = importlib.util.spec_from_file_location("toon_shader", SCRIPTS / "toon_shader.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("toon_shader missing")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _ensure_characters_collection() -> bpy.types.Collection:
    name = "Characters"
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def import_mixamo_fbx(
    fbx_path: Path,
    *,
    apply_toon: bool = True,
    scale: float = 1.0,
) -> list[str]:
    if not fbx_path.exists():
        raise FileNotFoundError(fbx_path)

    before = {obj.name for obj in bpy.data.objects}
    bpy.ops.import_scene.fbx(
        filepath=str(fbx_path),
        use_anim=True,
        ignore_leaf_bones=True,
        automatic_bone_orientation=True,
        bone_orientation=(0.0, 1.0, 0.0, 1.0),
    )

    imported = [obj for obj in bpy.data.objects if obj.name not in before]
    chars = _ensure_characters_collection()

    toon = _load_toon_shader() if apply_toon else None
    palette = [
        (0.95, 0.55, 0.65, 1.0),
        (0.45, 0.7, 0.95, 1.0),
        (0.95, 0.8, 0.45, 1.0),
    ]

    mesh_idx = 0
    for obj in imported:
        if obj.type == "ARMATURE":
            obj.name = f"Mixamo_{fbx_path.stem}_Armature"
        if obj.parent is None and obj.name not in chars.objects:
            chars.objects.link(obj)
            if obj.name in bpy.context.scene.collection.objects:
                bpy.context.scene.collection.objects.unlink(obj)

        if scale != 1.0:
            obj.scale = (scale, scale, scale)

        if apply_toon and obj.type == "MESH" and toon is not None:
            color = palette[mesh_idx % len(palette)]
            toon.assign_toon_material(obj, base_color=color)
            mesh_idx += 1

    return [obj.name for obj in imported]


if __name__ == "__main__":
    import argparse

    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]

    parser = argparse.ArgumentParser()
    parser.add_argument("fbx", type=Path)
    parser.add_argument("--no-toon", action="store_true")
    parser.add_argument("--scale", type=float, default=1.0)
    parser.add_argument("--blend", type=Path, default=ROOT / "scenes" / "inimi_world_template.blend")
    parser.add_argument("--save", action="store_true")
    args = parser.parse_args(argv)

    if args.blend.exists():
        bpy.ops.wm.open_mainfile(filepath=str(args.blend))
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)

    names = import_mixamo_fbx(args.fbx, apply_toon=not args.no_toon, scale=args.scale)
    for name in names:
        print("imported", name)

    if args.save:
        out = ROOT / "scenes" / f"inimi_world_{args.fbx.stem}.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(out))
        print("saved", out)
