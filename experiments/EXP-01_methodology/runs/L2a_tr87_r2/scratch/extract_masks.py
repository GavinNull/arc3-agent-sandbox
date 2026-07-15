"""Extract toggle-mask (row, col-offset) for a given history entry index,
given the known slot start column. Prints compact result only."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from util import load_history, diff_grids
from predict import SLOT_STARTS, find_highlight_slot

hist = load_history()
idx = int(sys.argv[1])
e = hist[idx]
prev = e["prev_grid"]
slot = find_highlight_slot(prev)
s = SLOT_STARTS[slot]
d = diff_grids(prev, e["next_grid"])
mask = []
for r, c, a, b in d:
    if r == 63:
        continue  # counter tick cell, not part of mask
    mask.append((r, c - s))
mask.sort()
print(f"entry {idx} action={e['action']} slot={slot} mask ({len(mask)} cells):")
print(mask)
