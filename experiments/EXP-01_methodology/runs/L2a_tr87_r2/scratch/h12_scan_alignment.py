"""Scan column-offset alignment: for each slot, try wide-block sub-grids at
column shift -6..+6 from the slot's own start, remap 10->7, diff directly
against all 7 template states, and report the best (lowest-diff) match
overall, to see if any offset gives an EXACT (0-diff) match."""
from __future__ import annotations
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from util import load_history, diff_grids

hist = load_history()
g0 = hist[0]["prev_grid"]

def block(grid, r0, c0, h, w):
    return [row[c0:c0+w] for row in grid[r0:r0+h]]

SLOT_STARTS = [15, 22, 29, 36, 43]

with open(Path(__file__).resolve().parent / "templates.json", encoding="utf-8") as fh:
    all_templates = json.load(fh)

best_overall = None
for slot_idx, s in enumerate(SLOT_STARTS):
    templates = all_templates[str(slot_idx)]
    best = (None, None, 999)
    for shift in range(-6, 7):
        c0 = s + shift
        if c0 < 0 or c0 + 5 > 64:
            continue
        wide_sub = block(g0, 40, c0, 7, 5)
        remapped = [[7 if v == 10 else v for v in row] for row in wide_sub]
        for idx, t in enumerate(templates):
            d = diff_grids(remapped, t)
            if len(d) < best[2]:
                best = (shift, idx, len(d))
    print(f"slot{slot_idx}: best shift={best[0]} idx={best[1]} diffs={best[2]}")
    if best_overall is None or best[2] < best_overall[1]:
        best_overall = (slot_idx, best[2])

print("global best:", best_overall)
