"""Bootstrap Inimi World starter scene: EEVEE, camera, lights, simple set."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
TEMPLATE = ROOT / "scenes" / "inimi_world_template.blend"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


configure_gpu = _load_module("configure_gpu", SCRIPTS / "configure_gpu.py").configure_gpu
toon_shader = _load_module("toon_shader", SCRIPTS / "toon_shader.py")


def _clean_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.armatures, bpy.data.actions):
        for item in list(block):
            if item.users == 0:
                block.remove(item)


def _configure_render() -> None:
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.fps = 24
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(ROOT / "renders" / "frame_")

    scene.eevee.taa_render_samples = 32
    scene.world = bpy.data.worlds.new("InimiWorldSky")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.55, 0.78, 0.98, 1.0)
    bg.inputs["Strength"].default_value = 1.0
    out = scene.world.node_tree.nodes.new("ShaderNodeOutputWorld")
    scene.world.node_tree.links.new(bg.outputs["Background"], out.inputs["Surface"])


def _add_collection(name: str) -> bpy.types.Collection:
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def _add_ground() -> bpy.types.Object:
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "Ground"
    toon_shader.assign_toon_material(ground, base_color=(0.35, 0.78, 0.35, 1.0))
    return ground


def _add_props() -> None:
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.2, location=(-4, 6, 1.2))
    tree = bpy.context.active_object
    tree.name = "Tree_Trunk"
    toon_shader.assign_toon_material(tree, base_color=(0.45, 0.28, 0.12, 1.0))

    bpy.ops.mesh.primitive_uv_sphere_add(radius=2.4, location=(-4, 6, 3.8))
    leaves = bpy.context.active_object
    leaves.name = "Tree_Leaves"
    toon_shader.assign_toon_material(leaves, base_color=(0.12, 0.55, 0.2, 1.0))

    bpy.ops.mesh.primitive_cube_add(size=2.5, location=(5, -3, 1.25))
    house = bpy.context.active_object
    house.name = "House_Base"
    toon_shader.assign_toon_material(house, base_color=(0.95, 0.75, 0.45, 1.0))


def _add_camera_and_light() -> None:
    bpy.ops.object.camera_add(location=(0, -14, 5), rotation=(1.1, 0, 0))
    cam = bpy.context.active_object
    cam.name = "MainCamera"
    bpy.context.scene.camera = cam

    bpy.ops.object.light_add(type="SUN", location=(6, -4, 12))
    sun = bpy.context.active_object
    sun.name = "SunKey"
    sun.data.energy = 3.0
    sun.rotation_euler = (0.8, 0.2, 0.6)


def bootstrap() -> Path:
    _clean_scene()
    gpu_lines = configure_gpu()
    for line in gpu_lines:
        print(line)

    _configure_render()
    chars = _add_collection("Characters")
    env = _add_collection("Environment")
    props = _add_collection("Props")

    ground = _add_ground()
    env.objects.link(ground)
    bpy.context.scene.collection.objects.unlink(ground)

    _add_props()
    for name in ("Tree_Trunk", "Tree_Leaves", "House_Base"):
        obj = bpy.data.objects[name]
        bpy.context.scene.collection.objects.unlink(obj)
        (props if name == "House_Base" else env).objects.link(obj)

    _add_camera_and_light()
    cam = bpy.data.objects["MainCamera"]
    bpy.context.scene.collection.objects.unlink(cam)
    props.objects.link(cam)

    sun = bpy.data.objects["SunKey"]
    bpy.context.scene.collection.objects.unlink(sun)
    env.objects.link(sun)

    TEMPLATE.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(TEMPLATE))
    print(f"saved template: {TEMPLATE}")
    return TEMPLATE


if __name__ == "__main__":
    bootstrap()
