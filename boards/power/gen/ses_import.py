"""Minimal Specctra .ses importer (KiCad 7's ImportSpecctraSES only works inside the GUI)."""
import re

import pcbnew


def import_ses(board, path):
    txt = open(path).read()
    res = re.search(r"\(routes\s*\(resolution (\w+) (\d+)\)", txt)
    unit, mult = res.group(1), int(res.group(2))
    scale = {"um": 1e-3, "mil": 0.0254, "mm": 1.0}[unit] / mult  # -> mm
    nm = lambda v: int(round(float(v) * scale * 1e6))
    # via padstacks: name -> (diameter, drill) from "Via[0-1]_800:400_um"
    netmap = {str(k): v for k, v in board.GetNetsByName().items()}
    layer = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu}
    out = txt[txt.index("(network_out"):]
    count = 0
    for m in re.finditer(r'\(net ("[^"]*"|\S+)(.*?)\n      \)', out, re.S):
        name = m.group(1).strip('"')
        net = netmap[name]
        body = m.group(2)
        for w in re.finditer(r"\(path (\S+) (\d+)\s+([-\d\s]+)\)", body):
            ly, width = layer[w.group(1)], nm(w.group(2))
            pts = list(map(int, w.group(3).split()))
            xy = [(nm(pts[i]), -nm(pts[i + 1])) for i in range(0, len(pts), 2)]
            for a, b in zip(xy, xy[1:]):
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(pcbnew.VECTOR2I(*a)); t.SetEnd(pcbnew.VECTOR2I(*b))
                t.SetWidth(width); t.SetLayer(ly); t.SetNet(net)
                board.Add(t); count += 1
        for v in re.finditer(r'\(via "Via\[0-1\]_(\d+):(\d+)_um" (-?\d+) (-?\d+)', body):
            via = pcbnew.PCB_VIA(board)
            via.SetPosition(pcbnew.VECTOR2I(nm(v.group(3)), -nm(v.group(4))))
            via.SetWidth(int(v.group(1)) * 1000); via.SetDrill(int(v.group(2)) * 1000)
            via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); via.SetNet(net)
            board.Add(via); count += 1
    return count
