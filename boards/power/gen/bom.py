"""Write fab/BOM.csv (hand-assembly shopping list) from design.py."""
import csv
import os
import sys
from collections import OrderedDict

sys.path.insert(0, os.path.dirname(__file__))
import design as D  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "fab", "BOM.csv")
rows = OrderedDict()
for p in D.PARTS.values():
    if p["ref"].startswith("H"):
        continue
    key = (p["mpn"], p["value"], p["fp"], p["dnp"])
    rows.setdefault(key, []).append(p["ref"])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Qty", "Refs", "Value", "Part / what to buy", "Footprint", "Fit", "Notes"])
    for (mpn, val, fp, dnp), refs in rows.items():
        notes = "; ".join(sorted({D.PARTS[r]["note"] for r in refs if D.PARTS[r]["note"]}))
        w.writerow([len(refs), " ".join(refs), val, mpn, fp, "DNP" if dnp else "fit", notes])
print("wrote", os.path.abspath(OUT))
