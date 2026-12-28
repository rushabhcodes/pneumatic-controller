"""Create an independent KiCad DRC/CAM view from the editable tsCircuit design."""
import json
from pathlib import Path
import pcbnew as k

DIST = Path("dist")
circuit = json.loads((DIST / "pneumatic-controller.circuit.json").read_text())
catalog = json.loads(Path("build/parts.json").read_text())
parts = {part["ref"]: part for part in catalog["parts"]}
by_type = {}
for element in circuit:
    by_type.setdefault(element["type"], []).append(element)

board = k.BOARD()
board.SetCopperLayerCount(4)
layers = {"top": k.F_Cu, "inner1": k.In1_Cu, "inner2": k.In2_Cu, "bottom": k.B_Cu}

def mm(v):
    return k.FromMM(round(v, 6))

def point(x, y):
    # Shift the export into positive editor coordinates; PCB Y is down in KiCad.
    return k.VECTOR2I(mm(x + 50), mm(50 - y))

def size(x, y):
    return k.VECTOR2I(mm(x), mm(y))

def line(start, end, layer, width, parent=board):
    obj = k.PCB_SHAPE(parent)
    obj.SetShape(k.SHAPE_T_SEGMENT)
    obj.SetStart(point(*start))
    obj.SetEnd(point(*end))
    obj.SetWidth(mm(width))
    obj.SetLayer(layer)
    parent.Add(obj)

def text(value, x, y, height, layer=k.F_SilkS, angle=0):
    obj = k.PCB_TEXT(board)
    obj.SetText(value)
    obj.SetPosition(point(x,y))
    obj.SetTextSize(size(height,height))
    obj.SetTextThickness(mm(0.15))
    obj.SetTextAngle(k.EDA_ANGLE(angle, k.DEGREES_T))
    obj.SetLayer(layer)
    board.Add(obj)

raw_nets = {net["source_net_id"]: net["name"] for net in by_type["source_net"]}
board_nets = {}
for name in sorted(raw_nets.values()):
    net = k.NETINFO_ITEM(board, name)
    board.Add(net)
    board_nets[name] = net
by_source_trace = {t["source_trace_id"]: t for t in by_type["source_trace"]}
trace_by_key = {}
for trace in by_source_trace.values():
    if trace["connected_source_net_ids"]:
        name = raw_nets[trace["connected_source_net_ids"][0]]
        trace_by_key[trace.get("subcircuit_connectivity_map_key")] = name

sources = {x["source_component_id"]: x for x in by_type["source_component"]}
ports = {x["source_port_id"]: x for x in by_type["source_port"]}
nets_by_pin = {}
nets_by_port = {}
for t in by_source_trace.values():
    for port_id in t["connected_source_port_ids"]:
        port = ports[port_id]
        if len(t["connected_source_net_ids"]) == 1:
            net_name = raw_nets[t["connected_source_net_ids"][0]]
            nets_by_port[port_id] = net_name
            nets_by_pin[(sources[port["source_component_id"]]["name"], str(port["pin_number"]))] = net_name

for part in parts.values():
    footprint = k.FOOTPRINT(board)
    ref, land = part["ref"], part["land"]
    footprint.SetFPID(k.LIB_ID("PneumaticController", ref))
    footprint.SetReference(ref)
    footprint.SetValue(part["mpn"] or part["value"])
    footprint.SetPosition(point(part["x"], part["y"]))
    footprint.Reference().SetVisible(False)
    footprint.Value().SetVisible(False)
    if part.get("manual"):
        footprint.SetAttributes(k.FP_THROUGH_HOLE | k.FP_EXCLUDE_FROM_POS_FILES)
    elif not part["mpn"]:
        footprint.SetAttributes(k.FP_EXCLUDE_FROM_POS_FILES | k.FP_EXCLUDE_FROM_BOM)
    else:
        footprint.SetAttributes(k.FP_SMD)
    for pin, x, y, width, height, *hole in land["pads"]:
        pad = k.PAD(footprint)
        pad.SetNumber(str(pin))
        pad.SetPosition(point(part["x"] + x, part["y"] + y))
        pad.SetSize(size(width,height))
        if hole:
            pad.SetAttribute(k.PAD_ATTRIB_PTH)
            pad.SetLayerSet(k.PAD.PTHMask())
            pad.SetShape(k.PAD_SHAPE_CIRCLE)
            pad.SetDrillSize(size(hole[0],hole[0]))
        else:
            pad.SetAttribute(k.PAD_ATTRIB_SMD)
            pad.SetLayerSet(k.PAD.SMDMask())
            pad.SetShape(k.PAD_SHAPE_RECT)
            if ref.startswith("TP") or (ref in ("U1","U2","U7","U12","U13") and pin == len(land["pads"])):
                mask = k.PAD.SMDMask()
                mask.RemoveLayer(k.F_Paste)
                pad.SetLayerSet(mask)
        net = part["pins"][str(pin)][1:]
        if net:
            pad.SetNet(board_nets[net[0]])
            assert nets_by_pin[(ref,str(pin))] == net[0], (ref,pin,net)
        # Add individual paste windows to exposed pads, leaving a diagonal web.
        if ref in ("U1","U2","U7","U12","U13") and pin == len(land["pads"]):
            nx = 1 if ref == "U7" else 2
            for ix in range(nx):
                for iy in range(2):
                    paste = k.PAD(footprint)
                    paste.SetAttribute(k.PAD_ATTRIB_SMD)
                    only_paste = k.LSET()
                    only_paste.AddLayer(k.F_Paste)
                    paste.SetLayerSet(only_paste)
                    paste.SetShape(k.PAD_SHAPE_RECT)
                    paste.SetSize(size(width / nx * 0.8, height / 2 * 0.8))
                    paste.SetPosition(point(part["x"] + (ix + 0.5)*width/nx - width/2,
                                            part["y"] + (iy + 0.5)*height/2 - height/2))
                    footprint.Add(paste)
        footprint.Add(pad)
    footprint.SetOrientationDegrees(part.get("rotation", 0))
    board.Add(footprint)

for idx, hole in enumerate(by_type["pcb_hole"], start=1):
    footprint = k.FOOTPRINT(board)
    footprint.SetReference(f"H{idx}")
    footprint.SetFPID(k.LIB_ID("PneumaticController",f"H{idx}"))
    footprint.Reference().SetVisible(False)
    footprint.Value().SetVisible(False)
    footprint.SetAttributes(k.FP_EXCLUDE_FROM_POS_FILES | k.FP_EXCLUDE_FROM_BOM)
    footprint.SetPosition(point(hole["x"],hole["y"]))
    d = hole["hole_diameter"]
    pad = k.PAD(footprint)
    pad.SetPosition(footprint.GetPosition())
    pad.SetSize(size(d,d))
    pad.SetDrillSize(size(d,d))
    pad.SetShape(k.PAD_SHAPE_CIRCLE)
    pad.SetAttribute(k.PAD_ATTRIB_NPTH)
    pad.SetLayerSet(k.PAD.UnplatedHoleMask())
    footprint.Add(pad)
    board.Add(footprint)

segments = set()

def track_segment(start, end, net):
    if not start or start["layer"] != end["layer"] or (start["x"],start["y"]) == (end["x"],end["y"]):
        return
    a = point(start["x"],start["y"])
    b = point(end["x"],end["y"])
    width = mm(min(start["width"],end["width"]))
    # Saved paths may retrace segments to reach every branch of a named net.
    key = (net, end["layer"], width, *sorted(((a.x,a.y),(b.x,b.y))))
    if a == b or key in segments:
        return
    segments.add(key)
    track = k.PCB_TRACK(board)
    track.SetStart(a)
    track.SetEnd(b)
    track.SetWidth(width)
    track.SetLayer(layers[end["layer"]])
    track.SetNet(board_nets[net])
    board.Add(track)

via_dimensions = {
    (round(v["x"],6),round(v["y"],6)): (v["outer_diameter"],v["hole_diameter"])
    for v in by_type.get("pcb_via", [])
}
vias = {}
for trace in by_type.get("pcb_trace", []):
    source = by_source_trace.get(trace.get("source_trace_id"), {})
    named = source.get("connected_source_net_ids", [])
    net = next((raw_nets[n] for n in named), None)
    net = net or trace_by_key.get(trace.get("subcircuit_connectivity_map_key"))
    net = net or raw_nets.get(trace.get("source_net_id"))
    net = net or raw_nets.get(trace.get("connection_name"))
    if net is None:
        endpoint_nets = {nets_by_port.get(port) for port in source.get("connected_source_port_ids", [])}
        if len(endpoint_nets) == 1:
            net = endpoint_nets.pop()
    if net is None:
        raise ValueError(f"Unresolved copper net in {trace['pcb_trace_id']} (keys {list(trace)})")
    previous = None
    for item in trace["route"]:
        if item["route_type"] == "via":
            x, y = item["x"], item["y"]
            key = (round(x,6), round(y,6))
            if previous:
                track_segment(previous, {**previous, "x":x, "y":y, "layer":item["from_layer"]}, net)
                previous = {**previous, "x":x, "y":y, "layer":item["to_layer"]}
            if key in vias:
                assert vias[key] == net
            else:
                vias[key] = net
                via = k.PCB_VIA(board)
                via.SetPosition(point(x,y))
                via.SetViaType(k.VIATYPE_THROUGH)
                via.SetLayerPair(k.F_Cu,k.B_Cu)
                diameter, drill = via_dimensions.get(key, (0.65, 0.30))
                via.SetWidth(k.F_Cu, mm(item.get("via_diameter") or diameter))
                via.SetDrill(mm(item.get("via_hole_diameter") or drill))
                via.SetFrontTentingMode(k.TENTING_MODE_TENTED)
                via.SetBackTentingMode(k.TENTING_MODE_TENTED)
                via.SetNet(board_nets[net])
                board.Add(via)
        elif item["route_type"] == "wire":
            track_segment(previous, item, net)
            previous = item
        elif item["route_type"] == "through_obstacle":
            previous = None

source_vias = {(round(v["x"],6),round(v["y"],6)) for v in by_type.get("pcb_via", [])}
if source_vias - set(vias):
    raise ValueError(f"vias missing from routed copper: {source_vias - set(vias)}")

width = catalog["boardSize"]["width"]
height = catalog["boardSize"]["height"]
outline = [(-width/2,-height/2),(width/2,-height/2),(width/2,height/2),(-width/2,height/2)]
for a,b in zip(outline,outline[1:]+outline[:1]):
    line(a,b,k.Edge_Cuts,0.05)
for silk in by_type.get("pcb_silkscreen_text", []):
    if not silk.get("pcb_component_id"):
        text(silk["text"],silk["anchor_position"]["x"],silk["anchor_position"]["y"],silk["font_size"],
             angle=silk.get("ccw_rotation",0))
for silk in by_type.get("pcb_silkscreen_line", []):
    line((silk["x1"],silk["y1"]),(silk["x2"],silk["y2"]),k.F_SilkS,silk.get("stroke_width",0.14))

p = DIST / "pneumatic-controller.kicad_pcb"
footprint_library = DIST / "PneumaticController.pretty"
footprint_library.mkdir(exist_ok=True)
for footprint in board.GetFootprints():
    k.PCB_IO_KICAD_SEXPR().FootprintSave(str(footprint_library.resolve()), footprint)
(DIST / "fp-lib-table").write_text(
    '(fp_lib_table (version 7) (lib (name "PneumaticController") (type "KiCad") '
    '(uri "${KIPRJMOD}/PneumaticController.pretty") (options "") (descr "Generated from tsCircuit")))\n'
)
k.SaveBoard(str(p), board)
# Four-layer prototype constraints, including the USB locating holes.
p.with_suffix(".kicad_dru").write_text(
    '(version 1)\n'
    '(rule "Four-layer prototype copper spacing" (constraint clearance (min 0.10mm)))\n'
    '(rule "Prototype via drill" (condition "A.Type == \'Via\'") (constraint hole_size (min 0.25mm)))\n'
    '(rule "Routed board edge" (constraint edge_clearance (min 0.35mm)))\n'
    '(rule "USB locating holes" (condition "A.memberOfFootprint(\'H1\') || A.memberOfFootprint(\'H2\') || B.memberOfFootprint(\'H1\') || B.memberOfFootprint(\'H2\')") '
    '(constraint hole_clearance (min 0.20mm)))\n'
)

print(f"KiCad export: {len(nets_by_pin)} source-connected pads, {len(vias)} unique routed via positions")
