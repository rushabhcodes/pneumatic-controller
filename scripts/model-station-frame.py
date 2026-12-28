"""Export the editable station fixture as Y-up glTF in metres.

Run from the repository root with Blender in background mode.
All layout dimensions below are millimetres, relative to the PCB centre.
"""

from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from station_geometry import REGULATOR_CENTERS, DIVIDER_OPENINGS, cut_opening, lettering, material, plate


bpy.ops.wm.read_factory_settings(use_empty=True)


powder_coat = material("Slate blue powder coat", (0.077, 0.126, 0.178))
anodized = material("Clear anodized aluminium", (0.66, 0.71, 0.76), metal=0.56)
inset = material("Dark blue rail inserts", (0.087, 0.142, 0.192))
tray_finish = material("Cool grey tray", (0.50, 0.61, 0.65), metal=0.12)
acrylic = material("Clear splash shield", (0.55, 0.8, 0.86), alpha=0.16)
label_ink = material("White engraved lettering", (0.94, 0.97, 0.99))
card = material("White test card", (0.9, 0.88, 0.78))
card_ink = material("Grey card lettering", (0.20, 0.23, 0.26))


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
divider = plate("Acrylic divider", (3, 192, 159), (-80, 29, 34.5), acrylic, 0.25)
for y, z, diameter in DIVIDER_OPENINGS:
    cut_opening(divider, (-85, y, z), (-75, y, z), diameter)
for y in (-68, 126):
    plate("Divider edge channel", (8, 7, 164), (-80, y, 37), powder_coat)
plate("Divider top edge channel", (8, 194, 6), (-80, 29, 116), powder_coat)

# The tray and test card sit under the downward-facing spray-head mount.
plate("Tray floor", (181, 188, 4), (-183.5, 19, -43), tray_finish, 1.5)
for x in (-272.5, -94.5):
    plate("Tray side", (3, 188, 11), (x, 19, -35.5), tray_finish, 0.6)
for y in (-73.5, 111.5):
    plate("Tray end", (175, 3, 11), (-183.5, y, -35.5), tray_finish, 0.6)
plate("Water test card", (60, 50, 0.5), (-156, 27, -40.75), card, 0.12)
lettering("WATER TEST CARD", (-156, 12, -40.48), 3, card_ink)

plate("Spray head support arm", (24, 80, 12), (-156, 90, 124), anodized)
plate("Head mounting plate", (67, 8, 46), (-156, 47, 108), powder_coat, 1.6)
lettering("SPRAY HEAD", (-156, 42.93, 113), 6, label_ink, upright=True)
lettering("PAASCHE A-AUAR-0", (-156, 42.93, 102), 4, label_ink, upright=True)
plate("Pressure switch mounting tab", (41, 8, 23), (-105, 47, 110), powder_coat)
lettering("PRESS", (-105, 42.93, 117), 4, label_ink, upright=True)
plate("Cup support arm", (16, 44, 8), (-207, 108, 132), anodized)
for x in (-225, -189):
    plate("Cup support saddle", (20, 25, 3), (x, 82, 137), inset, 1)
plate("Cup support bridge", (56, 8, 3), (-207, 92, 137), inset, 1)

# One divider-side carrier supports both valve saddles off the rear rail.
plate("Divider-side pneumatic carrier", (12, 78, 12), (-66, 103, 29), anodized, 1.3)
plate("Carrier rear cleat", (19, 18, 23), (-66, 132, 39.5), anodized)
plate("AIR valve saddle", (46, 25, 12), (-43, 66, 40), powder_coat, 1.5)
plate("PILOT valve saddle", (37, 23, 4.5), (-48, 101, 35.25), powder_coat, 1)

for channel, (x, y, z) in zip(("AIR", "PILOT"), REGULATOR_CENTERS, strict=True):
    plate(f"{channel} regulator bracket post", (17, 7, 57), (x, y+13, z+18.5), tray_finish)
    plate(f"{channel} regulator bracket saddle", (17, 14, 4), (x, y+11, z+46), tray_finish)
    lettering(channel, (x, y+15, z+48.02), 3.2, inset)

# The removable shelf supports the Hammond enclosure on the dry side.
plate("Controller service shelf", (146, 112, 5), (0, 0, -14.5), powder_coat, 2.5)
for x in (-48, 48):
    plate("Shelf riser", (12, 68, 28), (x, 0, -28.5), powder_coat, 1.5)
plate("Controller nameplate", (109, 3, 10), (0, -54, -14.5), inset, 1)
lettering("PNEUMATIC CONTROLLER", (0, -55.55, -14.5), 4.3, label_ink, upright=True)
plate("External supply parking pad", (98, 34, 2), (28, -76, -44), inset, 1)

output = Path("assembly/mechanical/station-frame.glb")
bpy.ops.export_scene.gltf(filepath=str(output.resolve()), export_format="GLB", export_apply=True)
