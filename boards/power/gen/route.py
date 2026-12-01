"""Autoroute kicad/scout_power.kicad_pcb with Freerouting, fill zones, run DRC.

    python3 gen/route.py [passes]
"""
import os
import subprocess
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ses_import import import_ses  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
KDIR = os.path.abspath(os.path.join(HERE, "..", "kicad"))
PCB = os.path.join(KDIR, "scout_power.kicad_pcb")
DSN = os.path.join(KDIR, "scout_power.dsn")
SES = os.path.join(KDIR, "scout_power.ses")
DRC = os.path.join(KDIR, "drc.rpt")
FR = os.path.expanduser("~/.local/share/freerouting/cli/freerouting-cli")


def main(passes="40"):
    board = pcbnew.LoadBoard(PCB)
    board.SynchronizeNetsAndNetClasses(True)
    # remove any previous routing
    for t in list(board.GetTracks()):
        board.Remove(t)
    if not pcbnew.ExportSpecctraDSN(board, DSN):
        raise SystemExit("DSN export failed")
    subprocess.run([FR, "-de", DSN, "-do", SES, "-mp", passes], check=True)
    n = import_ses(board, SES)
    print("imported", n, "track/via items")
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    pcbnew.SaveBoard(PCB, board)
    board = pcbnew.LoadBoard(PCB)
    pcbnew.WriteDRCReport(board, DRC, pcbnew.EDA_UNITS_MILLIMETRES, True)
    errs = {}
    lines = open(DRC).read().splitlines()
    for i, l in enumerate(lines):
        if "Severity: error" in l:
            k = lines[i - 1].split("]")[0] + "]"
            errs[k] = errs.get(k, 0) + 1
    print("tracks:", len(board.GetTracks()), "DRC errors:", errs or "none")


if __name__ == "__main__":
    main(*sys.argv[1:])
