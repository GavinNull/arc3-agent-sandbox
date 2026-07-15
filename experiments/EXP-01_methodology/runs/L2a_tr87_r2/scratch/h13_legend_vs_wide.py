"""Direct (non-rotated) diff between 10-family legend glyphs (cols12/35,
rows4/13/22, 7x7) and the 5 wide-block sub-glyphs (rows40-46, 7-wide crops
at cols 14,21,28,35,42), to check for an exact positional match (which
would reveal the correct crop/alignment)."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from util import load_history, diff_grids

hist = load_history()
g0 = hist[0]["prev_grid"]

def block(grid, r0, c0, h, w):
    return [row[c0:c0+w] for row in grid[r0:r0+h]]

row_bands = [4, 13, 22]
legend10 = {}
for rb in row_bands:
    for cs in (12, 35):
        legend10[f"r{rb}c{cs}"] = block(g0, rb, cs, 7, 7)

wide = {}
for i, cs in enumerate([14, 21, 28, 35, 42]):
    wide[f"wide{i}@{cs}"] = block(g0, 40, cs, 7, 7)

for lname, lb in legend10.items():
    for wname, wb in wide.items():
        d = diff_grids(lb, wb)
        if len(d) < 5:
            print(f"{lname} vs {wname}: diffs={len(d)}")

print("done (only printing near-matches, diffs<5)")
