"""Reusable Cocomelon-style toon/cel material node group."""

from __future__ import annotations

import bpy


GROUP_NAME = "InimiToon"
GROUP_LABEL = "Inimi Toon Shader"


def ensure_toon_group() -> bpy.types.ShaderNodeTree:
    if GROUP_NAME in bpy.data.node_groups:
        return bpy.data.node_groups[GROUP_NAME]

    group = bpy.data.node_groups.new(GROUP_NAME, "ShaderNodeTree")

    group.interface.new_socket("Base Color", in_out="INPUT", socket_type="NodeSocketColor")
    group.interface.new_socket("Shade Color", in_out="INPUT", socket_type="NodeSocketColor")
    group.interface.new_socket("Shade Threshold", in_out="INPUT", socket_type="NodeSocketFloat")
    group.interface.new_socket("Shade Smooth", in_out="INPUT", socket_type="NodeSocketFloat")
    group.interface.new_socket("Outline Width", in_out="INPUT", socket_type="NodeSocketFloat")
    group.interface.new_socket("Outline Color", in_out="INPUT", socket_type="NodeSocketColor")
    group.interface.new_socket("BSDF", in_out="OUTPUT", socket_type="NodeSocketShader")

    nodes = group.nodes
    links = group.links
    nodes.clear()

    in_node = nodes.new("NodeGroupInput")
    out_node = nodes.new("NodeGroupOutput")
    geom = nodes.new("ShaderNodeNewGeometry")
    dot = nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[1].position = 0.55
    mix = nodes.new("ShaderNodeMixRGB")
    mix.blend_type = "MULTIPLY"
    principled = nodes.new("ShaderNodeBsdfPrincipled")
    principled.inputs["Roughness"].default_value = 0.55
    principled.inputs["Specular IOR Level"].default_value = 0.15

    in_node.location = (-700, 0)
    geom.location = (-500, -120)
    dot.location = (-300, -80)
    ramp.location = (-100, 40)
    mix.location = (120, 120)
    principled.location = (340, 80)
    out_node.location = (560, 80)

    links.new(geom.outputs["Normal"], dot.inputs[0])
    links.new(dot.outputs["Value"], ramp.inputs["Fac"])
    links.new(in_node.outputs["Base Color"], mix.inputs[1])
    links.new(in_node.outputs["Shade Color"], mix.inputs[2])
    links.new(ramp.outputs["Color"], mix.inputs["Fac"])
    links.new(mix.outputs["Color"], principled.inputs["Base Color"])
    links.new(principled.outputs["BSDF"], out_node.inputs["BSDF"])

    return group


def assign_toon_material(obj: bpy.types.Object, *, base_color=(0.95, 0.55, 0.65, 1.0)) -> bpy.types.Material:
    mat_name = f"{obj.name}_Toon"
    mat = bpy.data.materials.get(mat_name) or bpy.data.materials.new(mat_name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    group_node = nodes.new("ShaderNodeGroup")
    group_node.node_tree = ensure_toon_group()
    group_node.inputs["Base Color"].default_value = base_color
    group_node.inputs["Shade Color"].default_value = (0.55, 0.2, 0.35, 1.0)
    group_node.inputs["Shade Threshold"].default_value = 0.45
    group_node.inputs["Shade Smooth"].default_value = 0.08

    links.new(group_node.outputs["BSDF"], out.inputs["Surface"])

    if obj.data and hasattr(obj.data, "materials"):
        if obj.data.materials:
            obj.data.materials[0] = mat
        else:
            obj.data.materials.append(mat)
    return mat
