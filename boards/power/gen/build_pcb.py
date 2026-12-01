"""Generate kicad/scout_power.kicad_pcb from design.py (placement + nets, unrouted).

Run with the system python that has KiCad's pcbnew module:
    python3 gen/build_pcb.py
"""
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(__file__))
import design as D  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
KDIR = os.path.join(HERE, "..", "kicad")
PCB = os.path.join(KDIR, "scout_power.kicad_pcb")
mm = pcbnew.FromMM


def V(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


def libpath(lib):
    if lib == D.LOCAL:
        return os.path.join(KDIR, "scout_power.pretty")
    return os.path.join(D.LIB, lib + ".pretty")


def add_text(board, txt, x, y, size=1.0, layer=pcbnew.F_SilkS, rot=0):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(txt)
    t.SetPosition(V(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(size * 0.15))
    t.SetTextAngleDegrees(rot)
    board.Add(t)


NETCLASS_BASE = {
    "bus_width": 12, "clearance": 0.2, "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25,
    "diff_pair_width": 0.2, "line_style": 0, "microvia_diameter": 0.3, "microvia_drill": 0.1,
    "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)", "wire_width": 6}
POWER_NETS = ["BAT+", "VIN_F", "VIN_BEC", "+5V", "+3V3", "GND"]


def apply_netclasses():
    """SaveBoard rewrites the .kicad_pro; put our net classes and rules back."""
    import json
    pro = os.path.splitext(PCB)[0] + ".kicad_pro"
    d = json.load(open(pro))
    d["net_settings"]["classes"] = [
        dict(NETCLASS_BASE, name="Default", track_width=0.3, via_diameter=0.8, via_drill=0.4),
        dict(NETCLASS_BASE, name="Power", clearance=0.3, track_width=0.8, via_diameter=1.0, via_drill=0.5),
    ]
    d["net_settings"]["netclass_patterns"] = [{"netclass": "Power", "pattern": n} for n in POWER_NETS]
    rules = d.setdefault("board", {}).setdefault("design_settings", {}).setdefault("rules", {})
    rules.update(min_clearance=0.2, min_track_width=0.25, min_via_diameter=0.6,
                 min_through_hole_diameter=0.3, min_copper_edge_clearance=0.4, min_hole_to_hole=0.5)
    json.dump(d, open(pro, "w"), indent=2)


def build(existing_tracks=None):
    board = pcbnew.BOARD()
    ds = board.GetDesignSettings()
    ds.SetCopperLayerCount(2)

    # outline with 2mm corner radius
    W, H, r = D.BOARD_W, D.BOARD_H, 2.0
    segs = [((r, 0), (W - r, 0)), ((W, r), (W, H - r)), ((W - r, H), (r, H)), ((0, H - r), (0, r))]
    for a, b in segs:
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(V(*a)); s.SetEnd(V(*b))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1))
        board.Add(s)
    for cx, cy, sx, sy in [(r, r, 0, r), (W - r, r, W - r, 0), (W - r, H - r, W, H - r), (r, H - r, r, H)]:
        a = pcbnew.PCB_SHAPE(board)
        a.SetShape(pcbnew.SHAPE_T_ARC)
        a.SetCenter(V(cx, cy)); a.SetStart(V(sx, sy)); a.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T))
        a.SetLayer(pcbnew.Edge_Cuts); a.SetWidth(mm(0.1))
        board.Add(a)

    netobj = {}
    for n in D.nets():
        ni = pcbnew.NETINFO_ITEM(board, n)
        board.Add(ni)
        netobj[n] = ni

    for p in D.PARTS.values():
        fp = pcbnew.FootprintLoad(libpath(p["lib"]), p["fp"])
        if fp is None:
            raise SystemExit(f"footprint not found: {p['lib']}:{p['fp']}")
        fp.SetReference(p["ref"])
        fp.SetValue(p["value"])
        fp.SetPath(pcbnew.KIID_PATH("/" + D.uid("sym", p["ref"])))
        board.Add(fp)
        fp.SetPosition(V(*p["pos"]))
        fp.SetOrientationDegrees(p["rot"])
        if p["ref"].startswith("H"):
            fp.Reference().SetVisible(False)
        for pad in fp.Pads():
            n = p["pads"].get(pad.GetNumber(), "")
            if n:
                pad.SetNet(netobj[n])
            elif pad.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
                pad.SetNetCode(0)

    # silkscreen labels
    add_text(board, "SCOUT POWER", 42.5, 27.0, 1.0)
    add_text(board, "SPARE", 50.0, 4.5, 0.8)
    add_text(board, "UART", 46.0, 9.0, 0.8)
    add_text(board, "OLED", 48.6, 13.5, 0.8)
    add_text(board, "BAT+   GND   5V", 16.0, 79.0, 1.0)
    add_text(board, "CANH  CANL  GND", 53.0, 79.0, 1.0)
    add_text(board, "CANH  CANL  GND", 70.0, 79.0, 1.0)
    add_text(board, "12V / BAT  ±50A", 22.0, 7.2, 1.0)
    add_text(board, "5V RAIL  ±25A", 63.0, 7.2, 1.0)
    add_text(board, "BEC: 9V pad OPEN", 53.4, 64.6, 0.8)

    # keep tracks/vias away from screws & standoffs (pour allowed: touching GND is fine)
    import math
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if pad.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
                continue
            c = pad.GetPosition()
            r = 3.0 if pcbnew.ToMM(pad.GetDrillSize().x) < 3 else 3.8
            ka = pcbnew.ZONE(board)
            ka.SetIsRuleArea(True)
            ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.B_Cu)
            ka.SetLayerSet(ls)
            ka.SetDoNotAllowTracks(True); ka.SetDoNotAllowVias(True)
            ka.SetDoNotAllowPads(False); ka.SetDoNotAllowFootprints(False)
            ka.SetDoNotAllowCopperPour(False)
            ol = ka.Outline(); ol.NewOutline()
            for i in range(24):
                a = 2 * math.pi * i / 24
                ol.Append(c.x + mm(r * math.cos(a)), c.y + mm(r * math.sin(a)))
            board.Add(ka)

    # GND pours on both layers
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer)
        z.SetNet(netobj["GND"])
        z.SetLocalClearance(mm(0.3))
        z.SetMinThickness(mm(0.25))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(mm(0.4))
        z.SetThermalReliefSpokeWidth(mm(0.5))
        ol = z.Outline()
        ol.NewOutline()
        for x, y in [(0.5, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (0.5, H - 0.5)]:
            ol.Append(mm(x), mm(y))
        board.Add(z)

    pcbnew.SaveBoard(PCB, board)
    apply_netclasses()
    print("wrote", os.path.abspath(PCB))
    return board


if __name__ == "__main__":
    build()
