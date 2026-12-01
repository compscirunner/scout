#!/usr/bin/env bash
# Export JLC Gerbers + drill + BOM from the routed board.
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf fab/gerbers fab/scout_power_jlc.zip && mkdir -p fab/gerbers
kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts \
  --subtract-soldermask --no-protel-ext -o fab/gerbers/ kicad/scout_power.kicad_pcb >/dev/null
kicad-cli pcb export drill --format excellon --excellon-separate-th -o fab/gerbers/ kicad/scout_power.kicad_pcb >/dev/null
(cd fab/gerbers && zip -q ../scout_power_jlc.zip ./*)
python3 gen/bom.py
kicad-cli pcb export svg --layers F.Cu,B.Cu,F.SilkS,Edge.Cuts --page-size-mode 2 --exclude-drawing-sheet \
  -o fab/scout_power_top.svg kicad/scout_power.kicad_pcb >/dev/null
echo "fab/scout_power_jlc.zip ready"
