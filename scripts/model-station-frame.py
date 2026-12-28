"""Export the editable station fixture as Y-up glTF in metres.

Run from the repository root with Blender in background mode.
All layout dimensions below are millimetres, relative to the PCB centre.
"""

from math import pi
from pathlib import Path

import bpy


bpy.ops.wm.read_factory_settings(use_empty=True)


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


powder_coat = material("Slate blue powder coat", (0.077, 0.126, 0.178))
anodized = material("Clear anodized aluminium", (0.66, 0.71, 0.76), metal=0.56)
inset = material("Dark blue rail inserts", (0.087, 0.142, 0.192))
tray_finish = material("Cool grey tray", (0.50, 0.61, 0.65), metal=0.12)
acrylic = material("Clear splash shield", (0.55, 0.8, 0.86), alpha=0.16)
label_ink = material("White engraved lettering", (0.94, 0.97, 0.99))
card = material("White test card", (0.9, 0.88, 0.78))
card_ink = material("Grey card lettering", (0.20, 0.23, 0.26))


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


def lettering(text, center, size, finish=label_ink, *, upright=False):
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


# The two rear posts and the crossbar leave the working side open.
plate("390 × 255 station base", (390, 255, 8), (-92, 32.5, -49), powder_coat, 4)
for x in (-268, 84):
    plate("Rear upright", (20, 20, 200), (x, 139, 55), anodized, 0.8)
    plate("Upright slot strip", (3, 0.6, 193), (x, 128.8, 55), inset, 0.2)
    plate("Post cap", (20.6, 20.6, 3), (x, 139, 156.5), inset, 0.7)

plate("Rear crossbar", (332, 20, 20), (-92, 139, 136), anodized, 0.8)
plate("Crossbar slot strip", (329, 0.6, 3), (-92, 128.8, 136), inset, 0.2)
plate("Pneumatic mounting rail", (150, 18, 14), (7, 139, 50), anodized)
plate("Pneumatic mounting rail slot strip", (146, 0.6, 3), (7, 129.8, 50), inset, 0.2)

# The clear divider spans the working depth between the wet and dry sides.
plate("Acrylic divider", (3, 192, 159), (-80, 29, 34.5), acrylic, 0.25)
for y in (-68, 126):
    plate("Divider edge channel", (8, 7, 164), (-80, y, 37), powder_coat)
plate("Divider top edge channel", (8, 194, 6), (-80, 29, 116), powder_coat)

# The tray and test card sit under the downward-facing spray-head mount.
plate("Tray floor", (181, 188, 4), (-183.5, 19, -43), tray_finish, 1.5)
for x in (-272.5, -94.5):
    plate("Tray side", (3, 188, 11), (x, 19, -35.5), tray_finish, 0.6)
for y in (-73.5, 111.5):
    plate("Tray end", (175, 3, 11), (-183.5, y, -35.5), tray_finish, 0.6)
plate("Water test card", (60, 50, 0.5), (-184, 16, -40.75), card, 0.12)
lettering("WATER TEST CARD", (-184, 1, -40.48), 3, card_ink)

plate("Spray head support arm", (24, 113, 12), (-184, 72.5, 124), anodized)
plate("Head mounting plate", (67, 8, 46), (-184, 27, 108), powder_coat, 1.6)
lettering("SPRAY HEAD", (-184, 22.93, 113), 6, upright=True)
lettering("PAASCHE A-AUAR-0", (-184, 22.93, 102), 4, upright=True)
plate("Pressure switch mounting tab", (41, 8, 23), (-131, 27, 110), powder_coat)
lettering("PRESS", (-131, 22.93, 110), 5, upright=True)
plate("Cup support arm", (16, 44, 8), (-235, 108, 132), anodized)
plate("Cup mounting position", (64, 22, 3), (-235, 82, 137), inset, 1)
lettering("27SC CUP", (-235, 82, 138.55), 5)

# The empty mounting pads identify vendor models that are still pending.
# Their faces are layout references rather than final drilled interfaces.
for channel, x, sku in (("AIR", -35, "2V02508FIT"), ("PILOT", 44, "3V106FIT")):
    plate(f"{channel} valve mount", (64, 20, 49), (x, 120, 19), powder_coat, 2)
    lettering(f"{channel} VALVE", (x, 109.93, 23), 5, upright=True)
    lettering(sku, (x, 109.93, 14), 4, upright=True)
    plate(f"{channel} regulator support", (62, 32, 6), (x, 114, 46), tray_finish)
    lettering(channel, (x, 97.93, 46), 3.6, inset, upright=True)

# The removable shelf supports the Hammond enclosure on the dry side.
plate("Controller service shelf", (146, 112, 5), (0, 0, -14.5), powder_coat, 2.5)
for x in (-48, 48):
    plate("Shelf riser", (12, 68, 28), (x, 0, -28.5), powder_coat, 1.5)
plate("Controller nameplate", (109, 3, 10), (0, -54, -14.5), inset, 1)
lettering("PNEUMATIC CONTROLLER", (0, -55.55, -14.5), 4.3, upright=True)
plate("External supply parking pad", (108, 24, 2), (14, -76, -44), inset, 1)
lettering("12 V DC SUPPLY", (14, -76, -42.94), 4.7)

output = Path("assembly/mechanical/station-frame.glb")
bpy.ops.export_scene.gltf(filepath=str(output.resolve()), export_format="GLB", export_apply=True)
