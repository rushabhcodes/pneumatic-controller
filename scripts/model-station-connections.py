"""Export the station's approximate hardware, services and case openings.

Run from the repository root with Blender in background mode. Coordinates
match model-station-frame.py. All part dimensions and routes are in mm.
"""

from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from station_geometry import (
    DIVIDER_OPENINGS, PRESS_GLAND, RIGHT_GLANDS, USB_GLAND,
    cut_opening, cylinder, lettering, material, plate, weld_cad_shell,
)


def export(path):
    bpy.ops.export_scene.gltf(filepath=str(Path(path).resolve()),
                              export_format="GLB", export_apply=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
case = Path("assembly/vendor/hammond-1554fgy-base.glb")
bpy.ops.import_scene.gltf(filepath=str(case.resolve()))
body = bpy.data.objects["1554F Box"]
weld_cad_shell(body)
for y, z in RIGHT_GLANDS:
    cut_opening(body, (51, y, z), (64, y, z), 7)
cut_opening(body, (-3.8, -49, PRESS_GLAND[1]), (-3.8, -37, PRESS_GLAND[1]), 7)
cut_opening(body, (-64, *USB_GLAND), (-51, *USB_GLAND), 9)
export("assembly/mechanical/controller-case-cable-openings.glb")

bpy.ops.wm.read_factory_settings(use_empty=True)
charcoal = material("Coil and connector housings", (0.028, 0.036, 0.045))
steel = material("Machined stainless steel", (0.56, 0.61, 0.68), metal=0.55)
aluminium = material("Pneumatic aluminium bodies", (0.36, 0.42, 0.49), metal=0.35)
brass = material("Brass fittings", (0.66, 0.39, 0.16), metal=0.55)
rubber = material("Cable backshells and grommets", (0.034, 0.042, 0.055))
jst = material("Wire harness plug", (0.82, 0.82, 0.75))
ink = material("Part labels", (0.91, 0.93, 0.98))
air = material("Orange atomizing air", (0.97, 0.232, 0.045))
pilot = material("Blue pilot air", (0.025, 0.54, 0.83))
feed = material("Grey supply air", (0.29, 0.35, 0.41))
fluid = material("Pale aqua gravity feed", (0.40, 0.78, 0.71), alpha=0.66)
cup_plastic = material("Vented reservoir", (0.69, 0.87, 0.84), alpha=0.52)
wire_red = material("Red power and switched leads", (0.83, 0.041, 0.053))
wire_black = material("Black returns and mains jacket", (0.025, 0.03, 0.036))
wire_press = material("Violet pressure pair", (0.39, 0.18, 0.58))
wire_usb = material("USB jacket", (0.19, 0.22, 0.25))


def tube(name, points, diameter, finish):
    points = [Vector(p) for p in points]
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 8
    curve.bevel_depth = diameter / 2000
    curve.bevel_resolution = 3
    curve.use_fill_caps = True
    # Round each waypoint with tangencies along the neighbouring segments.
    rounded = [points[0]]
    for a, b, c in zip(points, points[1:], points[2:]):
        radius = min(diameter * 2.5, (a - b).length * 0.42, (c - b).length * 0.42)
        left = b + (a - b).normalized() * radius
        right = b + (c - b).normalized() * radius
        for i in range(9):
            t = i / 8
            rounded.append((1 - t)**2 * left + 2 * t * (1 - t) * b + t*t * right)
    rounded.append(points[-1])
    strand = curve.splines.new("POLY")
    strand.points.add(len(rounded) - 1)
    for target, point in zip(strand.points, rounded):
        target.co = (*(point / 1000), 1)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    curve.materials.append(finish)


def fitting(name, body, tube_end, finish=brass, diameter=9):
    cylinder(name, body, tube_end, diameter, finish, sides=6)


def grommet(name, start, end, outside, clearance):
    ring = cylinder(name, start, end, outside, rubber)
    a, b = Vector(start), Vector(end)
    axis = (b - a).normalized()
    cut_opening(ring, a - axis, b + axis, clearance)


# AIR 2V025-08 envelope and PILOT 3V1-06 envelope.
plate("AIR valve brass body", (50, 26, 18), (-35, 94, 9), brass, 2)
plate("AIR solenoid coil", (29, 28, 25), (-35, 91, 30.5), charcoal, 2)
plate("AIR coil lead gland", (10, 5, 9), (-35, 75, 29), rubber)
lettering("AIR", (-35, 76.94, 37), 4.5, ink, upright=True)
fitting("AIR valve inlet", (-10, 94, 9), (-3, 94, 9))
fitting("AIR valve outlet", (-60, 94, 9), (-67, 94, 9))

plate("PILOT valve body", (30, 22, 19), (44, 94, 8), aluminium, 1.5)
plate("PILOT solenoid coil", (24, 23, 24), (44, 94, 29.5), charcoal, 2)
plate("PILOT coil lead gland", (9, 5, 8), (44, 80, 32), rubber)
lettering("PILOT", (44, 82.44, 38), 4.1, ink, upright=True)
fitting("PILOT P inlet", (59, 94, 8), (66, 94, 8), diameter=8)
fitting("PILOT A outlet", (29, 94, 8), (23, 94, 8), diameter=8)
fitting("PILOT R exhaust", (44, 83, 2), (44, 77, 2), diameter=8)

# Spray head, 27SC-style reservoir and local normally-open pressure switch.
plate("Head saddle", (28, 19, 9), (-184, 15, 88), aluminium)
cylinder("Spray head body", (-184, 7, 29), (-184, 7, 87), 31, steel)
cylinder("Spray head piston cap", (-184, 7, 87), (-184, 7, 95), 20, charcoal)
cylinder("Nozzle retaining nut", (-184, 7, 23), (-184, 7, 30), 24, brass, sides=6)
cylinder("Downward fluid nozzle", (-184, 7, 16), (-184, 7, 23), 12, steel)
fitting("Atomizing port fitting", (-168.5, 7, 58), (-159, 7, 58))
fitting("PILOT activation fitting", (-168.5, 7, 40), (-159, 7, 40), diameter=8)
fitting("Fluid inlet fitting", (-199.5, 7, 72), (-209, 7, 72))
cylinder("Cup reservoir envelope", (-235, 81, 135), (-235, 81, 184), 41, cup_plastic)
cap = cylinder("Vented cap", (-235, 81, 184), (-235, 81, 188), 43, jst)
cut_opening(cap, (-235, 81, 183), (-235, 81, 189), 2.5)
cylinder("Reservoir outlet neck", (-235, 81, 124), (-235, 81, 136), 11, brass, sides=6)
plate("Pressure switch body", (28, 20, 24), (-131, 14, 91), charcoal, 1.8)
fitting("Pressure switch inlet", (-131, 14, 79), (-131, 14, 73), diameter=7)
plate("Pressure switch cable entry", (8, 6, 7), (-118, 10, 92), rubber)

# Supply block, field connection and service cables.
plate("12 V DC supply envelope", (76, 27, 24), (28, -76, -31), charcoal, 2.5)
lettering("12 V DC", (28, -76, -18.96), 5.5, ink)
plate("Air isolation and filter assembly envelope", (27, 29, 36), (88, 101, -21), aluminium, 1.8)
plate("Air isolation handle", (16, 9, 10), (88, 101, 1), charcoal)
fitting("Shop air quick-connect", (101.5, 101, -17), (113, 101, -17))
fitting("Isolated air outlet", (74.5, 101, -17), (68, 101, -17))
fitting("Supply air tee barrel", (60, 101, -17), (67, 101, -17))
fitting("Supply air tee branch", (63, 101, -17), (63, 107, -17))
fitting("Atomizing pressure tee", (-145, 7, 58), (-136, 7, 58))
fitting("Pressure tee branch", (-140.5, 7, 58), (-140.5, 7, 65), diameter=7)
cylinder("Pilot exhaust muffler", (51, 76, -28), (51, 76, -38), 10, brass)
fitting("Pilot muffler inlet", (51, 76, -28), (51, 76, -22), diameter=8)

# Connect to the MAR-1 inlet on the bottom and to the radial outlet on +X.
for x in (-35, 44):
    fitting("Regulator bottom inlet adapter", (x, 109, 49), (x, 109, 41), diameter=8)
    fitting("Regulator radial outlet adapter", (x + 8, 109, 64), (x + 17, 109, 64), diameter=8)

for y, z in RIGHT_GLANDS:
    grommet("Right wall harness gland", (55, y, z), (61.5, y, z), 10, 5.5)
grommet("Front wall pressure gland", (-3.8, -41, 4.8), (-3.8, -46, 4.8), 10, 5.5)
grommet("Left wall USB gland", (-55, *USB_GLAND), (-61.5, *USB_GLAND), 12, 7.5)
for y, z, diameter in DIVIDER_OPENINGS:
    grommet("Divider feedthrough", (-82.5, y, z), (-77.5, y, z), diameter + 3, diameter - 2)

for y, _ in RIGHT_GLANDS:
    plate("JST harness plug", (6, 6.6, 5.2), (35.5, y, 4.8), jst)
plate("J4 harness plug", (6.6, 6, 5.2), (-3.8, -27.5, 4.8), jst)
plate("J5 USB-C receptacle envelope", (8, 9, 3.4), (-31.7, -1.5, 2.5), steel)
plate("USB device plug", (11, 11, 6.0), (-40, -1.5, 2.9), rubber)
plate("Off-station USB host plug", (10, 18, 7), (-56, -113, -37), rubber)
plate("Off-station USB host shell", (8, 6, 3), (-56, -125, -37), steel)
plate("Off-station AC inlet", (13, 12, 11), (119, -77, -34), rubber)
export("assembly/mechanical/station-hardware.glb")

# Run the services as separate selectable CAD so the routing can be inspected.
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

tube("Shop air inlet", [(128,101,-17), (113,101,-17)], 7, feed)
tube("Isolated air into tee", [(68,101,-17), (67,101,-17)], 6, feed)
tube("Supply air to AIR regulator", [(60,101,-17), (42,101,-17), (23,126,-12),
    (-34,125,3), (-35,109,24), (-35,109,41)], 6, feed)
tube("Supply air to PILOT regulator", [(63,107,-17), (63,120,-17), (44,124,-8),
    (44,109,24), (44,109,41)], 6, feed)

tube("Regulated AIR into AIR valve", [(-18,109,64), (0,109,64), (9,99,58),
    (9,94,18), (9,94,9), (-3,94,9)], 6, air)
tube("Regulated PILOT into PILOT valve", [(61,109,64), (72,109,64), (78,96,50),
    (78,94,13), (76,94,8), (66,94,8)], 4, pilot)
tube("AIR valve to sensing tee", [(-67,94,9), (-72,94,9), (-72,96,31),
    (-69,83,97), (-68,64,103), (-91,64,103), (-110,62,101),
    (-121,28,89), (-126,7,64), (-136,7,58)], 6, air)
tube("Sensing tee to atomizing port", [(-145,7,58), (-159,7,58)], 6, air)
tube("Sensing tee to pressure switch", [(-140.5,7,65), (-140.5,7,70),
    (-131,14,70), (-131,14,73)], 4, air)
tube("PILOT valve to head actuator", [(23,94,8), (17,94,8), (13,89,14),
    (3,79,63), (-66,79,75), (-93,79,75), (-111,62,72),
    (-130,15,42), (-148,7,40), (-159,7,40)], 4, pilot)
tube("PILOT exhaust to muffler", [(44,77,2), (44,69,2), (50,68,-13),
    (51,76,-16), (51,76,-22)], 4, feed)
tube("Vented cup gravity feed", [(-235,81,124), (-235,81,111),
    (-231,59,91), (-224,7,72), (-209,7,72)], 6, fluid)

tube("USB data and logic power", [(-45,-1.5,2.9), (-64,-1.5,2.9), (-69,-3,2.9),
    (-70,-38,-1), (-70,-65,-28), (-63,-86,-37), (-56,-104,-37)], 4.6, wire_usb)
tube("External AC cord", [(66,-77,-30), (79,-77,-30), (99,-77,-34), (112.5,-77,-34)],
    4.2, wire_black)

for sign, finish in ((-1, wire_red), (1, wire_black)):
    shift = sign * 1.05
    tube(f"J1 DC supply {finish.name}", [(38,16+shift,4.8), (63,16+shift,4.8),
        (85,16+shift,4.8), (88,-17+shift,-7), (86,-47+shift,-27),
        (64,-52+shift,-27), (46+shift,-62.5,-27)], 1.6, finish)
    tube(f"J2 AIR coil {finish.name}", [(38,-15.5+shift,4.8), (63,-15.5+shift,4.8),
        (75,-15.5+shift,7), (77,40+shift,18), (60,58+shift,22),
        (0,58+shift,22), (-35+shift,69,24), (-35+shift,72.5,29)], 1.6, finish)
    tube(f"J3 PILOT coil {finish.name}", [(38,shift,4.8), (63,shift,4.8),
        (67,shift,9), (67,47+shift,20), (54,63+shift,27),
        (44+shift,72,31), (44+shift,77.5,32)], 1.6, finish)

for sign in (-1, 1):
    shift = sign * 0.9
    tube(f"J4 pressure switch lead {sign}", [(-3.8+shift,-30,4.8),
        (-3.8+shift,-50,4.8), (-12,-59+shift,8), (-33,-59+shift,17),
        (-62,-50+shift,43), (-96,-50+shift,43), (-105,-36+shift,51),
        (-117,-3+shift,78), (-118,7,92+shift)], 1.45, wire_press)
export("assembly/mechanical/station-routed-services.glb")
