"""Build the original station reference meshes with Blender 4.3+."""
from math import pi, sin, cos
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / "assembly" / "models"
# The existing PCB is the native tsCircuit assembly origin (mid-plane).
PCB = Vector((103, 20, 83))
MM_TO_M = 0.001  # glTF uses metres.

bpy.ops.wm.read_factory_settings(use_empty=True)
MODELS.mkdir(parents=True, exist_ok=True)


def location(point):
    x, y, z = Vector(point) - PCB
    return Vector((x, -y, z)) * MM_TO_M


def material(name, color, metallic=0, roughness=0.42, alpha=1):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, alpha)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, alpha)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Alpha"].default_value = alpha
    if alpha < 1:
        mat.surface_render_method = "BLENDED"
    return mat


alu = material("Satin aluminum", (0.43, 0.52, 0.61), 0.55)
steel = material("Stainless steel", (0.62, 0.68, 0.72), 0.68)
rail = material("Frame", (0.10, 0.14, 0.20), 0.34)
slot = material("Extrusion slots", (0.033, 0.046, 0.067))
dark = material("Charcoal polymer", (0.034, 0.046, 0.063))
case = material("Controller enclosure", (0.092, 0.14, 0.21))
card = material("Water test card", (0.91, 0.88, 0.80))
guard = material("Clear polycarbonate", (0.45, 0.74, 0.86), alpha=0.25)
clear = material("Reservoir wall", (0.71, 0.87, 0.92), alpha=0.42)
water = material("Water", (0.11, 0.47, 0.66), roughness=0.24, alpha=0.55)
cyan = material("AIR tube", (0.017, 0.46, 0.70))
orange = material("PILOT tube", (0.91, 0.26, 0.065))
red = material("12 V and coil positive", (0.66, 0.07, 0.10))
brass = material("Brass fitting", (0.64, 0.39, 0.13), 0.62)
rubber = material("Cable jacket", (0.016, 0.022, 0.032))
ivory = material("Connector housing", (0.78, 0.77, 0.63))
print_ink = material("Markings", (0.82, 0.88, 0.91))


def finish(obj, name, mat, bevel=0):
    obj.name = name
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Edge radius", "BEVEL")
        mod.width = bevel * MM_TO_M
        mod.segments = 3
        obj.modifiers.new("Face normals", "WEIGHTED_NORMAL")
    return obj


def block(name, at, size, mat, bevel=0.6):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location(at))
    obj = bpy.context.object
    obj.dimensions = [dimension * MM_TO_M for dimension in size]
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(obj, name, mat, bevel)


def cylinder(name, start, end, diameter, mat, sides=32, taper=None, bevel=0):
    p, q = location(start), location(end)
    bpy.ops.mesh.primitive_cone_add(
        vertices=sides, radius1=diameter * MM_TO_M / 2,
        radius2=(taper if taper is not None else diameter) * MM_TO_M / 2,
        depth=(q-p).length, location=(p+q)/2)
    obj = bpy.context.object
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = (q-p).to_track_quat("Z", "Y")
    for face in obj.data.polygons:
        face.use_smooth = len(face.vertices) == 4 and sides > 8
    return finish(obj, name, mat, bevel)


def tube(name, points, diameter, mat):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 12
    curve.bevel_depth = diameter * MM_TO_M / 2
    curve.bevel_resolution = 3
    curve.use_fill_caps = True
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points)-1)
    for handle, point in zip(spline.bezier_points, points):
        handle.co = location(point)
        handle.handle_left_type = handle.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    return finish(obj, name, mat)


def label(name, at, size, mat=print_ink):
    text = bpy.data.curves.new(name, "FONT")
    text.body = name
    text.align_x = "CENTER"
    text.align_y = "CENTER"
    text.size = size * MM_TO_M
    obj = bpy.data.objects.new(name, text)
    obj.location = location(at)
    bpy.context.collection.objects.link(obj)
    return finish(obj, name, mat)


def drill(plate, start, end, diameter):
    cutter = cylinder("Drill tool", start, end, diameter, alu, sides=32)
    bpy.context.view_layer.objects.active = plate
    mod = plate.modifiers.new("Through hole", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.object = cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def export_group(name, build):
    before = set(bpy.context.scene.objects)
    build()
    bpy.ops.object.select_all(action="DESELECT")
    for obj in set(bpy.context.scene.objects) - before:
        obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=str(MODELS / f"{name}.glb"), export_format="GLB",
        use_selection=True, export_apply=True, export_yup=True,
        export_cameras=False, export_lights=False)


def frame():
    block("Base plate", (0, -1, 6), (324, 184, 8), rail, 2)
    block("Wet-side drip tray", (-66, 5, 11.5), (176, 143, 3), alu, 2)
    for x in (-153, 21):
        block("Tray side lip", (x, 5, 15), (2, 143, 7), steel)
    for y in (-66, 76):
        block("Tray end lip", (-66, y, 15), (176, 2, 7), steel)
    for x in (-143, 143):
        for y in (-72, 70):
            cylinder("Isolating foot", (x, y, 0), (x, y, 2), 20, rubber)
    for x in (-133, 139):
        block("Vertical extrusion", (x, -70, 106), (20, 20, 192), alu, 1)
        for dx in (-5, 5):
            block("Vertical T-slot", (x+dx, -59.9, 106), (2, 0.22, 188), slot, 0.07)
        block("Upright cap", (x, -70, 202), (20.2, 20.2, 2), dark)
    block("Rear crossmember", (3, -70, 180), (252, 20, 20), alu, 1)
    for z in (175, 185):
        block("Crossmember T-slot", (3, -59.9, z), (248, 0.22, 2), slot, 0.07)
    block("Spray head rail", (-55, -31, 120), (15, 75, 13), alu, 1.4)
    block("Pneumatics mounting rail", (92, -59.2, 94), (113, 6, 20), rail, 1.5)
    block("Controller support rail", (103, -41, 70), (106, 38, 8), rail)
    block("Test card", (-55, 7, 13.7), (72, 53, 0.8), card, 0.05)
    label("WATER TEST CARD", (-55, 27, 14.15), 3.6, rail)


def shield():
    block("Overspray shield", (36, 2, 101), (3, 128, 171), guard, 0.65)
    for y in (-63, 67):
        block("Shield edge support", (36, y, 101), (8, 6, 174), rail, 0.8)
    for z in (15.5, 187):
        block("Shield edge cap", (36, 2, z), (8, 134, 5), rail)


def dry_tray():
    tray = block("Removable controller tray", (103, 20, 74.8), (106, 88, 2), case, 1)
    for x in (73, 133):
        for y in (-2.25, 42.25):
            drill(tray, (x, y, 73.6), (x, y, 76), 3.4)
            cylinder("6 mm M3 standoff", (x, y, 75.8), (x, y, 82.2), 5.5, brass, sides=6)
            cylinder("M3 screw head", (x, y, 83.8), (x, y, 85.1), 5.8, steel)
            block("Screw head slot", (x, y, 85.12), (2.8, 0.45, 0.12), slot, 0.04)
    block("Rear wall", (103, -23, 84), (106, 2, 18), case)
    # Wall rails leave open service bays at the USB and keyed XH plugs.
    for x in (51, 155):
        for y in (-18, 58):
            block("Side rail", (x, y, 84), (2, 11, 18), case)
    for x in (65, 140):
        block("Front rail", (x, 63, 84), (27, 2, 18), case)


def lid():
    block("Removable clear lid", (103, 20, 94.5), (106, 88, 2.8), guard, 1.1)
    for x in (51, 155):
        block("Cover side lip", (x, 20, 93), (2.6, 88, 4), case)
    for y in (-23, 63):
        block("Cover end lip", (103, y, 93), (106, 2.6, 4), case)
    block("Lid label strip", (102, 57, 96.05), (62, 8, 0.4), case)
    label("PNEUMATIC CONTROLLER", (102, 57, 96.32), 3.65)


def fitting(name, body_end, hose_end, diameter=10, accent=cyan):
    body, end = Vector(body_end), Vector(hose_end)
    mid = body.lerp(end, 0.68)
    cylinder(name + " hex", body, mid, diameter, brass, sides=6, bevel=0.3)
    cylinder(name + " collet", mid, end, diameter*0.86, accent, bevel=0.2)


def spray_head():
    x, y = -55, 7
    cylinder("Air cap and nozzle", (x, y, 64), (x, y, 83), 4.5, steel, taper=18, bevel=0.2)
    cylinder("Air-cap collar", (x, y, 83), (x, y, 89), 21, brass, bevel=0.3)
    cylinder("Spray body", (x, y, 89), (x, y, 120), 25, steel, bevel=1.2)
    cylinder("Independent needle actuator", (x, y, 119), (x, y, 143), 23, alu, bevel=1.1)
    cylinder("Needle adjuster", (x, y, 143), (x, y, 149), 13, dark, bevel=0.6)
    block("Head clamp", (x, -6, 121), (34, 11, 16), rail, 1.5)
    fitting("Atomizing inlet", (-42, 2, 104), (-31, 2, 104), accent=cyan)
    fitting("Activation inlet", (-42, 1, 132), (-31, 1, 132), accent=orange)
    fitting("Fluid adapter", (-68, 8, 112), (-75, 8, 112), accent=steel)
    tube("Rigid gravity-feed elbow", [(-75, 8, 112), (-86, 8, 112), (-91, 8, 119),
         (-91, 8, 139)], 7, steel)


def reservoir():
    x, y = -91, 8
    cylinder("Cup drain stem", (x, y, 137), (x, y, 145), 10, steel)
    # Open internal profile capped by a separate vented lid.
    wall_profile = [(145, 6), (151, 15), (184, 20), (185, 20), (185, 18.5),
                    (184, 18.5), (152, 13.5), (147, 5.5)]
    angles = 48
    vertices = [location((x+r*cos(i*2*pi/angles), y+r*sin(i*2*pi/angles), z))
                for z, r in wall_profile for i in range(angles)]
    faces = [(p*angles+i, p*angles+(i+1)%angles, ((p+1)%len(wall_profile))*angles+(i+1)%angles,
              ((p+1)%len(wall_profile))*angles+i)
             for p in range(len(wall_profile)) for i in range(angles)]
    mesh = bpy.data.meshes.new("Gravity cup")
    mesh.from_pydata(vertices, [], faces)
    obj = bpy.data.objects.new("27SC cup reference", mesh)
    bpy.context.collection.objects.link(obj)
    finish(obj, "27SC cup reference", clear)
    cylinder("Water at demonstration level", (x, y, 152.1), (x, y, 170), 25.9, water, taper=32.5)
    cap = cylinder("Vented cup cap", (x, y, 184), (x, y, 188), 40.8, steel, bevel=0.6)
    drill(cap, (x, y, 183.8), (x, y, 188.5), 2.2)


def pilot_valve():
    # AirTAC flying-lead family envelope, catalog p. 25.
    x, y, z = 118, -48, 75
    adapter = block("2 mm pilot bracket", (x, y, z-1), (38, 34, 2), alu)
    for dx in (-7.5, 7.5):
        drill(adapter, (x+dx, y-8, z-2.3), (x+dx, y-8, z+0.3), 4.5)
        cylinder("M4 pilot mounting screw", (x+dx, y-8, z-3.6), (x+dx, y-8, z+3), 4, steel)
    block("3V1 valve body", (x, y, z+9), (23, 30, 18), alu, 0.8)
    block("PILOT coil with flying lead", (x, y-1, z+37), (23, 32, 37), dark, 1.6)
    cylinder("Coil retaining nut", (x, y, z+55.5), (x, y, z+63.5), 18, steel, sides=8)
    fitting("Pilot P", (x, y-15, z+8), (x, y-23, z+8), accent=orange)
    fitting("Pilot A", (x, y+15, z+8), (x, y+23, z+8), accent=orange)
    fitting("Pilot R", (x+11.5, y, z+10.5), (x+20, y, z+10.5), accent=brass)
    cylinder("Pilot lead gland", (x+11, y, z+42), (x+18, y, z+42), 6, rubber)
    label("PILOT", (x, y+21, z+9), 3.2, dark)


def air_valve():
    x, y, z = 67, -48, 75
    block("AIR valve adapter", (x, y, z-1), (42, 35, 2), alu)
    block("2/2 NC valve candidate", (x, y, z+10), (32, 27, 20), brass, 1.8)
    block("AIR coil", (x, y, z+33), (29, 27, 29), dark, 1.7)
    cylinder("AIR retaining nut", (x, y, z+47), (x, y, z+52), 13, steel, sides=6)
    fitting("AIR inlet", (x, y-13, z+10), (x, y-23, z+10), accent=cyan)
    fitting("AIR outlet", (x, y+13, z+10), (x, y+23, z+10), accent=cyan)
    cylinder("AIR lead gland", (x+13, y, z+34), (x+19, y, z+34), 6, rubber)
    label("AIR", (x+14, y+15, z+11), 3.2, dark)


def regulators():
    for x, accent in [(65, cyan), (113, orange)]:
        y = -46
        block("Regulator body", (x, y, 151), (32, 27, 22), alu, 1.5)
        block("Regulator hanger", (x, -61, 152), (33, 4, 40), rail)
        cylinder("Adjuster knob", (x, y, 161), (x, y, 179), 20, dark, sides=24, bevel=0.9)
        cylinder("Adjustment accent", (x, y, 176), (x, y, 179), 20.1, accent)
        cylinder("Regulator bowl", (x-6, y, 129), (x-6, y, 141), 15, clear, taper=19)
        cylinder("Gauge case", (x+8, -32, 151), (x+8, -23, 151), 21, dark, bevel=0.55)
        cylinder("Gauge face", (x+8, -23, 151), (x+8, -22.4, 151), 17.6, card)
        cylinder("Gauge needle", (x+8, -22.15, 151), (x+12, -22.15, 155), 0.7, dark, sides=8)
        fitting("Supply inlet", (x-16, y, 150), (x-23, y, 150), accent=dark)
        fitting("Regulated outlet", (x+16, y, 150), (x+24, y, 150), accent=accent)


def pressure_switch():
    x, y, z = -19, 3, 103
    block("Dry-contact switch body envelope", (x, y, z+11), (13, 17, 20), dark, 1.3)
    cylinder("Pressure switch stem", (x, y, z), (x, y, z+3), 12, brass, sides=6)
    block("Switch terminal boot", (x, y, z+22), (9, 9, 5), rubber)
    fitting("Pressure tee branch inline", (-19, -4, z), (-19, -12, z), accent=cyan)
    fitting("Pressure tee branch to head", (-20, 1, z), (-27, 1, z), accent=cyan)


def tubing():
    tube("Incoming air and shared block / vent", [(18, -87, 149), (24, -57, 149),
         (34, -50, 150), (42, -46, 150)], 6, dark)
    block("Manual block and vent", (23, -61, 150), (14, 15, 13), brass, 1)
    block("Isolation lever", (24, -61, 160), (18, 4, 4), red, 0.7)
    tube("Regulator feed branch", [(32, -51, 150), (45, -81, 151), (70, -85, 151),
         (86, -75, 151), (90, -46, 150)], 5, dark)
    tube("AIR regulator to NC valve", [(89, -46, 150), (95, -53, 135), (94, -72, 115),
         (81, -80, 91), (67, -71, 85)], 4.6, cyan)
    tube("PILOT regulator to 3/2 valve", [(137, -46, 150), (148, -60, 132),
         (144, -76, 102), (133, -82, 89), (118, -71, 83)], 4.6, orange)
    tube("Atomizing AIR line", [(67, -25, 85), (59, -27, 99), (48, -55, 104),
         (28, -84, 108), (-9, -80, 108), (-19, -58, 105), (-19, -12, 103)], 4.6, cyan)
    tube("AIR tee to atomizing port", [(-27, 1, 103), (-29, 1.7, 104), (-31, 2, 104)], 4.6, cyan)
    tube("PILOT activation line", [(118, -25, 83), (112, -30, 102), (95, -62, 112),
         (62, -82, 120), (26, -87, 128), (-2, -77, 134), (-24, -45, 134),
         (-28, -9, 132), (-31, 1, 132)], 4.3, orange)
    tube("PILOT exhaust outside enclosure", [(138, -48, 85.5), (146, -49, 85.5),
         (153, -57, 82), (155, -70, 76)], 4.5, dark)
    cylinder("Exhaust muffler envelope", (155, -69, 77), (155, -78, 73), 8, brass, sides=16)


def harness():
    block("USB-C plug and strain relief", (62, 21.5, 86.5), (13.5, 9, 5), rubber, 0.9)
    tube("USB cable to host", [(55, 21.5, 86.5), (43, 29, 85), (45, 55, 77), (54, 84, 59),
         (62, 101, 46)], 3.5, rubber)
    for y, name in [(4, "12 V"), (20, "PILOT"), (35.5, "AIR")]:
        block(name + " XH receptacle", (138.7, y, 87), (7, 6.3, 4.3), ivory, 0.55)
    block("PRESS XH receptacle", (99.2, 47.7, 87), (6.3, 6.2, 4.3), ivory, 0.55)
    for offset, color in [(-0.7, red), (0.7, rubber)]:
        tube("12 V supply lead", [(142, 4+offset, 87), (155, 4+offset, 87), (164, 1+offset, 78),
             (169, -17+offset, 34), (166, -30+offset, 17), (176.6, -39+offset, 9.5)], 1.25, color)
        tube("J2 AIR coil lead", [(142, 35.5+offset, 87), (154, 37+offset, 87),
             (163, 26+offset, 88), (162, -15+offset, 96), (145, -43+offset, 106),
             (112, -45+offset, 109), (86, -48+offset, 109)], 1.03, color)
        tube("J3 PILOT coil lead", [(142, 20+offset, 87), (153, 20+offset, 87),
             (158, 8+offset, 97), (154, -24+offset, 114), (136, -48+offset, 117)], 1.03, color)
    tube("J4 pressure-switch cable", [(99.2, 51, 87), (97, 60, 86), (83, 68, 80), (57, 63, 79),
         (49, 52, 80), (46, -55, 87), (31, -83, 97), (8, -81, 114), (-16, -45, 128),
         (-19, 3, 127)], 2.1, rubber)
    block("External 12 V supply envelope", (198, -39, 9.5), (43, 28, 17), case, 2.1)
    label("12 V DC", (198, -39, 18.08), 4.3)


for filename, build in [
    ("frame", frame), ("shield", shield), ("controller-tray", dry_tray),
    ("controller-lid", lid), ("spray-head", spray_head), ("gravity-cup", reservoir),
    ("air-valve", air_valve), ("pilot-valve", pilot_valve), ("regulators", regulators),
    ("pressure-switch", pressure_switch), ("tubing", tubing), ("harness", harness),
]:
    export_group(filename, build)
