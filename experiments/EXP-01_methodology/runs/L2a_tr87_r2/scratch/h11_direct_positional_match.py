"""Direct (non-shape-invariant) positional comparison: for each slot i,
take the wide-block (rows40-46) sub-grid at slot i's OWN column range
(SLOT_STARTS[i]..+5, same as its toggle box, width5 not width7), remap
10->7, and diff directly (cell-by-cell, no rotation/flip) against each of
that slot's 7 captured template states. Look for an exact (0-diff) match,
which would be the "answer key printed above" reading."""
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

print("=== direct positional diff: wide-block(row40-46, slot's own col range, 10->7) vs each template idx ===")
for slot_idx, s in enumerate(SLOT_STARTS):
    wide_sub = block(g0, 40, s, 7, 5)
    remapped = [[7 if v == 10 else v for v in row] for row in wide_sub]
    templates = all_templates[str(slot_idx)]
    print(f"-- slot{slot_idx} (cols {s}-{s+4}) --")
    print("   wide_sub (raw):", wide_sub)
    print("   wide_sub (10->7):", remapped)
    for idx, t in enumerate(templates):
        d = diff_grids(remapped, t)
        print(f"   idx{idx}: diffs={len(d)}" + (" *** EXACT MATCH ***" if not d else ""))
