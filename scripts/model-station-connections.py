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
    DIVIDER_OPENINGS, PRESS_GLAND, REGULATOR_CENTERS, RIGHT_GLANDS, USB_GLAND,
    cut_opening, cut_with, cylinder, lettering, material, plate, weld_cad_shell,
)


def export(path):
    bpy.ops.export_scene.gltf(filepath=str(Path(path).resolve()),
                              export_format="GLB", export_apply=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
case = Path("assembly/vendor/hammond-1554fgy-base.glb")
bpy.ops.import_scene.gltf(filepath=str(case.resolve()))
body = bpy.data.objects["1554F Box"]
weld_cad_shell(body)
opening = plate("Right harness service opening", (18, 44.5, 10.5),
                (57.5, 0.25, 4.8), None, bevel=0)
cut_with(body, opening)
cut_opening(body, (-3.8, -49, PRESS_GLAND[1]), (-3.8, -37, PRESS_GLAND[1]), 7)
cut_opening(body, (-64, *USB_GLAND), (-51, *USB_GLAND), 9)
export("assembly/mechanical/controller-case-cable-openings.glb")

bpy.ops.wm.read_factory_settings(use_empty=True)
charcoal = material("Coil and connector housings", (0.028, 0.036, 0.045))
steel = material("Machined stainless steel", (0.56, 0.61, 0.68), metal=0.55)
aluminium = material("Pneumatic aluminium bodies", (0.36, 0.42, 0.49), metal=0.35)
harness_plate = material("Removable harness gland plate", (0.12, 0.23, 0.32), metal=0.24)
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


# Both outlets face the divider and their pass-throughs share those axes.
plate("AIR valve brass body", (50, 26, 18), (-39, 66, 55), brass, 2)
plate("AIR solenoid coil", (29, 28, 25), (-39, 63, 76.5), charcoal, 2)
plate("AIR coil lead gland", (10, 5, 9), (-39, 47, 75), rubber)
lettering("AIR", (-39, 48.94, 83), 4.5, ink, upright=True)
fitting("AIR valve inlet", (-14, 66, 55), (-7, 66, 55))
fitting("AIR valve outlet", (-64, 66, 55), (-71, 66, 55))

plate("PILOT valve body", (30, 22, 19), (-49, 101, 47), aluminium, 1.5)
plate("PILOT solenoid coil", (24, 23, 24), (-49, 101, 68.5), charcoal, 2)
plate("PILOT coil lead gland", (9, 5, 8), (-49, 87, 71), rubber)
lettering("PILOT", (-49, 89.44, 77), 4.1, ink, upright=True)
fitting("PILOT P inlet", (-34, 101, 47), (-27, 101, 47), diameter=8)
fitting("PILOT A outlet", (-64, 101, 47), (-71, 101, 47), diameter=8)
fitting("PILOT R exhaust", (-49, 90, 41), (-49, 84, 41), diameter=8)

# Spray head, 27SC-style reservoir and local normally-open pressure switch.
plate("Head saddle", (28, 19, 9), (-156, 35, 88), aluminium)
cylinder("Spray head body", (-156, 27, 29), (-156, 27, 87), 31, steel)
cylinder("Spray head piston cap", (-156, 27, 87), (-156, 27, 95), 20, charcoal)
cylinder("Nozzle retaining nut", (-156, 27, 23), (-156, 27, 30), 24, brass, sides=6)
cylinder("Downward fluid nozzle", (-156, 27, 16), (-156, 27, 23), 12, steel)
fitting("Atomizing port fitting", (-140.5, 27, 58), (-131, 27, 58))
fitting("PILOT activation fitting", (-140.5, 27, 40), (-131, 27, 40), diameter=8)
fitting("Fluid inlet fitting", (-171.5, 27, 72), (-181, 27, 72))
cylinder("Cup reservoir envelope", (-207, 81, 135), (-207, 81, 184), 41, cup_plastic)
cap = cylinder("Vented cap", (-207, 81, 184), (-207, 81, 188), 43, jst)
cut_opening(cap, (-207, 81, 183), (-207, 81, 189), 2.5)
cylinder("Reservoir outlet neck", (-207, 81, 124), (-207, 81, 136), 11, brass, sides=6)
plate("Pressure switch body", (28, 20, 24), (-105, 34, 91), charcoal, 1.8)
fitting("Pressure switch inlet", (-105, 34, 79), (-105, 34, 73), diameter=7)
plate("Pressure switch cable entry", (8, 6, 7), (-92, 30, 92), rubber)

# Supply block, field connection and service cables.
plate("12 V DC supply envelope", (76, 27, 24), (28, -76, -31), charcoal, 2.5)
lettering("12 V DC", (28, -76, -18.96), 5.5, ink)
plate("Air isolation and filter assembly envelope", (27, 29, 36), (88, 101, -21), aluminium, 1.8)
plate("Air isolation handle", (16, 9, 10), (88, 101, 1), charcoal)
fitting("Shop air quick-connect", (101.5, 101, -17), (113, 101, -17))
fitting("Isolated air outlet", (74.5, 101, -17), (68, 101, -17))
fitting("Supply air tee barrel", (60, 101, -17), (67, 101, -17))
fitting("Supply air tee branch", (63, 101, -17), (63, 107, -17))
fitting("Atomizing pressure tee", (-115, 27, 58), (-106, 27, 58))
fitting("Pressure tee branch", (-110.5, 27, 58), (-110.5, 27, 65), diameter=7)
cylinder("Pilot exhaust muffler", (-55, 81, 3), (-55, 81, -7), 10, brass)
fitting("Pilot muffler inlet", (-55, 81, 3), (-55, 81, 9), diameter=8)

# The MAR-1's bottom inlet and +X radial outlet remain accessible.
for x, y, z in REGULATOR_CENTERS:
    fitting("Regulator bottom inlet adapter", (x, y, z), (x, y, z-8), diameter=8)
    fitting("Regulator radial outlet adapter", (x+8, y, z+15), (x+17, y, z+15), diameter=8)

panel = plate("Right-side removable harness gland plate", (3.8, 51, 16),
              (59.4, 0.25, 4.8), harness_plate, bevel=0.7)
for y, z in RIGHT_GLANDS:
    cut_opening(panel, (56, y, z), (63, y, z), 7)
    grommet("Right-side strain relief", (58, y, z), (63.5, y, z), 9.5, 5.5)
for y in (-23.5, 24):
    cylinder("Harness panel mounting screw", (60.6, y, 4.8), (62.4, y, 4.8),
             3, steel)

plate("Coil harness clip support", (17, 8, 17.5), (70, 37, -3.25), harness_plate)
clip = plate("Twin coil harness strain relief clip", (17, 7, 10), (70, 37, 9.5), rubber, 0.7)
for x, z in ((66, 8.1), (74, 10.55)):
    cut_opening(clip, (x, 32, z), (x, 42, z), 6)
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
tube("Supply air to AIR regulator", [(60,101,-17), (48,101,-17), (22,123,-12),
    (8,123,13), (8,117,41), (8,117,54)], 6, feed)
tube("Supply air to PILOT regulator", [(63,107,-17), (65,125,-17),
    (59,125,19), (59,117,43), (59,117,54)], 6, feed)

tube("Regulated AIR into AIR valve", [(25,117,77), (35,117,77), (35,99,75),
    (22,67,64), (8,66,55), (-7,66,55)], 6, air)
tube("Regulated PILOT into PILOT valve", [(76,117,77), (86,117,77), (87,101,63),
    (70,101,47), (-15,101,47), (-27,101,47)], 4, pilot)
tube("AIR valve to sensing tee", [(-71,66,55), (-99,66,55), (-99,27,58),
    (-106,27,58)], 6, air)
tube("Sensing tee to atomizing port", [(-115,27,58), (-131,27,58)], 6, air)
tube("Sensing tee to pressure switch", [(-110.5,27,65), (-110.5,27,70),
    (-105,34,70), (-105,34,73)], 4, air)
tube("PILOT valve to head actuator", [(-71,101,47), (-91,101,47),
    (-96,31,40), (-120,27,40), (-131,27,40)], 4, pilot)
tube("PILOT exhaust to muffler", [(-49,84,41), (-49,81,34), (-54,81,17),
    (-55,81,9)], 4, feed)
tube("Vented cup gravity feed", [(-207,81,124), (-207,81,111),
    (-203,62,91), (-196,27,72), (-181,27,72)], 6, fluid)

tube("USB data and logic power", [(-45,-1.5,2.9), (-64,-1.5,2.9), (-69,-3,2.9),
    (-70,-38,-1), (-70,-65,-28), (-63,-86,-37), (-56,-104,-37)], 4.6, wire_usb)
tube("External AC cord", [(66,-77,-30), (79,-77,-30), (99,-77,-34), (112.5,-77,-34)],
    4.2, wire_black)

for sign, finish in ((-1, wire_red), (1, wire_black)):
    shift = sign * 1.05
    tube(f"J1 DC supply {finish.name}", [(38,16+shift,4.8), (64,16+shift,4.8),
        (66,16+shift,-4), (78,16+shift,-8), (84,-23+shift,-16),
        (78,-48+shift,-27), (64,-52+shift,-27), (46+shift,-62.5,-27)], 1.6, finish)
    tube(f"J2 AIR coil {finish.name}", [(38,-15.5+shift,4.8), (64,-15.5+shift,4.8),
        (74+shift,-15.5,5), (74+shift,50,12), (55,56+shift,23),
        (-18,53+shift,31), (-39+shift,46,59), (-39+shift,44.5,75)], 1.6, finish)
    tube(f"J3 PILOT coil {finish.name}", [(38,shift,4.8), (64,shift,4.8),
        (66+shift,8,5), (66+shift,50,9.5), (55,65+shift,20),
        (12,72+shift,23), (-29,74+shift,33), (-49+shift,80,55),
        (-49+shift,84.5,71)], 1.6, finish)

for sign in (-1, 1):
    shift = sign * 0.9
    tube(f"J4 pressure switch lead {sign}", [(-3.8+shift,-30,4.8),
        (-3.8+shift,-50,4.8), (-12,-58+shift,8), (-35,-58+shift,26),
        (-58,-50+shift,48), (-65,-43+shift,55), (-92,-43+shift,55),
        (-94,-28+shift,67), (-92,18+shift,81), (-92,27,92+shift)], 1.45, wire_press)
export("assembly/mechanical/station-routed-services.glb")
