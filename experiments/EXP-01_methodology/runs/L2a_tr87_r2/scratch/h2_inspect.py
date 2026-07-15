"""Inspect legend patterns vs slot toggle-boxes to test H2: does the
blinking box's pattern need to match one of the legend patterns to
trigger level completion? Only prints small 7x7/7x5 sub-patterns, never
full grids."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from util import load_history

hist = load_history()
g0 = hist[0]["prev_grid"]

def block(grid, r0, c0, h, w):
    return [row[c0:c0+w] for row in grid[r0:r0+h]]

def show(name, b):
    print(name)
    for row in b:
        print(" ", row)
    print()

# 12 legend patterns: 3 row-bands (4-10,13-19,22-28), each has 4 blocks of
# width 7 at col starts 12,22(actually 22-28 is second),35,45 per NOTES.
# NOTES: left pair col12-18/22-28, right pair col35-41/45-51
row_bands = [4, 13, 22]
col_starts = [12, 22, 35, 45]
for rb in row_bands:
    for cs in col_starts:
        show(f"legend r{rb} c{cs}", block(g0, rb, cs, 7, 7))

# wide block rows 40-46 col14-48 (35 wide) -- print in 5-wide chunks aligned
# to slot starts for comparison
show("wide block r40 full (14-48)", block(g0, 40, 14, 7, 35))

# toggle boxes rows 51-57 for each slot start
SLOT_STARTS = [15, 22, 29, 36, 43]
for s in SLOT_STARTS:
    show(f"toggle box slot@{s} (initial)", block(g0, 51, s, 7, 5))
