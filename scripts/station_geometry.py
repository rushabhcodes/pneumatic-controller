"""Blender helpers for the station's millimetre-based layout."""

import bpy
from math import pi

import bmesh
from mathutils import Vector


def cylinder(name, start, end, diameter, finish=None, sides=32):
    a, b = Vector(start) / 1000, Vector(end) / 1000
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=sides, radius=diameter / 2000, depth=(b - a).length,
        location=(a + b) / 2,
        rotation=(b - a).to_track_quat("Z", "Y").to_euler(),
    )
    obj = bpy.context.object
    obj.name = name
    if finish:
        obj.data.materials.append(finish)
    return obj


def cut_opening(body, start, end, diameter):
    tool = cylinder("Clearance cutter", start, end, diameter)
    cut_with(body, tool)


def cut_with(body, tool):
    modifier = body.modifiers.new("Service opening", "BOOLEAN")
    modifier.object = tool
    modifier.operation = "DIFFERENCE"
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.data.objects.remove(tool, do_unlink=True)


def weld_cad_shell(obj):
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    bmesh.ops.remove_doubles(mesh, verts=list(mesh.verts), dist=0.0000002)
    assert all(edge.is_manifold for edge in mesh.edges), f"Open CAD shell: {obj.name}"
    mesh.to_mesh(obj.data)
    mesh.free()


# Openings sit on the straight sections of the tubes through the walls.
DIVIDER_OPENINGS = ((66, 55, 10), (101, 47, 8), (-43, 55, 9))
RIGHT_GLANDS = ((16, 4.8), (-15.5, 4.8), (0, 4.8))
PRESS_GLAND = (-3.8, 4.8)
USB_GLAND = (-1.5, 2.9)
REGULATOR_CENTERS = ((8, 117, 62), (59, 117, 62))


def material(name, rgb, *, metal=0, alpha=1):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, alpha)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Roughness"].default_value = 0.3
    shader.inputs["Alpha"].default_value = alpha
    if alpha < 1:
        mat.surface_render_method = "BLENDED"
        mat.use_backface_culling = True
    return mat


def plate(name, size, center, finish, bevel=0.6):
    bpy.ops.mesh.primitive_cube_add(size=1, location=tuple(v / 1000 for v in center))
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = tuple(v / 1000 for v in size)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(finish)
    if bevel:
        rounded_edges = obj.modifiers.new("Edge break", "BEVEL")
        rounded_edges.width = bevel / 1000
        rounded_edges.segments = 3
        normals = obj.modifiers.new("Face normals", "WEIGHTED_NORMAL")
        normals.keep_sharp = True
    return obj


def lettering(text, center, size, finish, *, upright=False):
    bpy.ops.object.text_add(
        location=tuple(v / 1000 for v in center),
        rotation=(pi / 2, 0, 0) if upright else (0, 0, 0),
    )
    obj = bpy.context.object
    obj.name = text
    obj.data.body = text
    obj.data.align_x = "CENTER"
    obj.data.align_y = "CENTER"
    obj.data.size = size / 1000
    obj.data.materials.append(finish)
    bpy.ops.object.convert(target="MESH")
