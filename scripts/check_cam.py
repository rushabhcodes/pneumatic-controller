"""Compare Gerber copper attributes and Excellon holes with tsCircuit and KiCad."""
from collections import Counter
import csv
import json
from pathlib import Path
import re
import pcbnew as k

dist = Path("dist")
cam = dist / "cam-prototype"
circuit = json.loads((dist / "pneumatic-controller.circuit.json").read_text())
board = k.LoadBoard(str(dist / "pneumatic-controller.kicad_pcb"))

def absolute(x, y):
    # Decimal Gerber and Excellon both use a bottom-up axis.
    return round(x + 50, 4), round(y - 50, 4)

def xy(point):
    return round(k.ToMM(point.x), 4), round(-k.ToMM(point.y), 4)

def read_copper(path):
    traces, flashes, pads = set(), set(), {}
    apertures = {}
    net, pad, pos, selected = None, None, None, None
    for row in path.read_text().splitlines():
        if row == "%TD*%":
            net, pad = None, None
        elif row.startswith("%TO.N,"):
            net = row[6:-2]
        elif row.startswith("%TD.N"):
            net = None
        elif row.startswith("%TO.P,"):
            pad = tuple(row[6:-2].split(",")[:2])
        elif row.startswith("%TD.P"):
            pad = None
        elif match := re.fullmatch(r"%ADD(\d+)C,([\d.]+)\*%",row):
            apertures[int(match[1])] = float(match[2])
        elif match := re.fullmatch(r"D(\d+)\*",row):
            selected = int(match[1])
        elif match := re.fullmatch(r"X(-?\d+)Y(-?\d+)D0([123])\*",row):
            point = (round(int(match[1])/1e6,4), round(int(match[2])/1e6,4))
            mode = match[3]
            if mode == "1" and pos and point != pos:
                traces.add((net, *sorted((pos,point)), apertures.get(selected)))
            elif mode == "3":
                if pad:
                    pads[pad] = (net, point)
                else:
                    flashes.add((net,point,apertures.get(selected)))
            pos = point
    return traces, flashes, pads

pins, net_names = {}, {}
parts_by_id = {x["source_component_id"]:x["name"] for x in circuit if x["type"] == "source_component"}
for entry in circuit:
    if entry["type"] == "source_net":
        net_names[entry["source_net_id"]] = entry["name"]
    elif entry["type"] == "source_port":
        pins[entry["source_port_id"]] = (parts_by_id[entry["source_component_id"]], str(entry["pin_number"]))
expected_nets = {}
port_centers = {pins[entry["source_port_id"]]:absolute(entry["x"],entry["y"])
                for entry in circuit if entry["type"] == "pcb_port"}
for entry in circuit:
    if entry["type"] == "source_trace":
        for pin in entry["connected_source_port_ids"]:
            for net in entry["connected_source_net_ids"]:
                expected_nets[pins[pin]] = net_names[net]

copper = {layer:read_copper(cam / f"pneumatic-controller-{file}") for layer,file in (
  (k.F_Cu,"F_Cu.gtl"),(k.In1_Cu,"In1_Cu.g1"),(k.In2_Cu,"In2_Cu.g2"),(k.B_Cu,"B_Cu.gbl"))}
for key, net in expected_nets.items():
    flash = copper[k.F_Cu][2].get(key)
    assert flash == (net,port_centers[key]), (key,net,port_centers[key],flash)

tracks, via_flashes = 0, 0
for track in board.GetTracks():
    net = track.GetNetname()
    if isinstance(track,k.PCB_VIA):
        for layer in copper:
            diameter = round(k.ToMM(track.GetWidth(layer)),6)
            if (net,xy(track.GetPosition()),diameter) not in copper[layer][1]:
                raise AssertionError(("via annulus missing from Gerber",net,xy(track.GetPosition()),layer,diameter))
            via_flashes += 1
    else:
        ends = sorted((xy(track.GetStart()),xy(track.GetEnd())))
        record = (net,*ends,round(k.ToMM(track.GetWidth()),6))
        assert record in copper[track.GetLayer()][0], ("track missing from Gerber",record)
        tracks += 1

def drill_key(x,y,d):
    return round(x,3), round(y,3), round(d,3)

def drill_file(path):
    tool_dia = {}
    hits = Counter()
    active = None
    for row in path.read_text().splitlines():
        if match := re.fullmatch(r"T(\d+)C([\d.]+)",row):
            tool_dia[match[1]] = float(match[2])
        elif match := re.fullmatch(r"T(\d+)",row):
            active = tool_dia[match[1]]
        elif match := re.fullmatch(r"X(-?[\d.]+)Y(-?[\d.]+)",row):
            hits[drill_key(float(match[1]),float(match[2]),active)] += 1
    return hits

plated, nonplated = Counter(), Counter()
hole_fields = {"pcb_via":"hole_diameter","pcb_plated_hole":"hole_diameter","pcb_hole":"hole_diameter"}
for entry in circuit:
    if entry["type"] not in hole_fields:
        continue
    target = nonplated if entry["type"] == "pcb_hole" else plated
    center = absolute(entry["x"],entry["y"])
    target[drill_key(*center,entry[hole_fields[entry["type"]]])] += 1

for suffix, expected in [("PTH",plated),("NPTH",nonplated)]:
    actual = drill_file(cam/f"pneumatic-controller-{suffix}.drl")
    extra = list((actual-expected).elements())
    for x,y,d in (expected-actual).elements():
        # Decimal output quantizes coordinates to 1 um. Handle signed half-grid rounding.
        same_hit = next((hit for hit in extra
                         if abs(hit[0]-x)<0.00101 and abs(hit[1]-y)<0.00101 and hit[2]==d),None)
        assert same_hit is not None, (suffix,x,y,d,extra)
        extra.remove(same_hit)
    assert not extra, (suffix,extra)

placements = {fp.GetReference():fp for fp in board.GetFootprints()}
with (dist/"placement.csv").open() as file:
    placement_rows = list(csv.DictReader(file))
for row in placement_rows:
    footprint = placements[row["Ref"]]
    assert xy(footprint.GetPosition()) == absolute(float(row["PosX"]),float(row["PosY"]))
    assert footprint.GetOrientationDegrees() % 360 == float(row["Rot"]) % 360
    assert footprint.GetLayer() == k.F_Cu and row["Side"] == "top"

# All routed vias are tented on both faces. Check the KiCad settings and the
# exported open-mask flashes at their centres independently.
for file, method in [("F_Mask.gts","GetFrontTentingMode"),("B_Mask.gbs","GetBackTentingMode")]:
    _, flashes, pads = read_copper(cam/f"pneumatic-controller-{file}")
    flashed = {point for _,point,_ in flashes} | {point for _,point in pads.values()}
    for track in board.GetTracks():
        if isinstance(track,k.PCB_VIA):
            assert getattr(track,method)() == k.TENTING_MODE_TENTED
            assert xy(track.GetPosition()) not in flashed, ("mask opening on tented via",file,xy(track.GetPosition()))

drc = json.loads((dist/"kicad-drc.json").read_text())
counts = Counter(item["severity"] for item in drc["violations"])
summary = {
    "revision":"P0.2",
    "schematic_nets_with_copper_pads":len(set(expected_nets.values())),
    "source_connected_pads_matching_gerber":len(expected_nets),
    "kicad_tracks_matching_gerber":tracks,
    "routed_vias_matching_all_four_copper_layers":via_flashes//4,
    "plated_drills_matching_circuit_json":sum(plated.values()),
    "mounting_drills_matching_circuit_json":sum(1 for e in circuit if e["type"] == "pcb_hole" and not e.get("pcb_component_id")),
    "nonplated_drills_matching_circuit_json":sum(nonplated.values()),
    "placement_rows_matching_kicad":len(placement_rows),
    "unrouted_connections":len(drc["unconnected_items"]),
    "kicad_drc_errors":counts["error"],
    "kicad_drc_warnings":dict(Counter(item["type"] for item in drc["violations"] if item["severity"]=="warning")),
    "tscircuit_pcb_errors":dict(Counter(item["type"] for item in circuit if item["type"].startswith("pcb_") and item["type"].endswith("_error"))),
}
(dist/"verification.json").write_text(json.dumps(summary,indent=2)+"\n")
print(json.dumps(summary,indent=2))
assert not summary["unrouted_connections"] and not summary["kicad_drc_errors"] and not summary["tscircuit_pcb_errors"]
