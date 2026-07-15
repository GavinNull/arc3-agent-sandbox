"""Reset and summarize the initial grid: nonzero cell regions, value histogram,
without dumping full 64x64 grid."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gridenv
from util import record_transition

f = gridenv.reset()
grid = f.grids[-1]
print("state:", f.state, "levels_completed:", f.levels_completed,
      "win_levels:", f.win_levels, "available:", f.available_actions,
      "action_count:", f.action_count)

# histogram of values
from collections import Counter
cnt = Counter()
for row in grid:
    cnt.update(row)
print("value histogram:", dict(cnt))

# bounding box per nonzero value
boxes = {}
for r, row in enumerate(grid):
    for c, v in enumerate(row):
        if v != 0:
            if v not in boxes:
                boxes[v] = [r, r, c, c]
            else:
                b = boxes[v]
                b[0] = min(b[0], r); b[1] = max(b[1], r)
                b[2] = min(b[2], c); b[3] = max(b[3], c)
print("bounding boxes (value: [rmin,rmax,cmin,cmax]):")
for v, b in sorted(boxes.items()):
    print(f"  {v}: {b}")

# save this reset as a "prev_grid" baseline for later use, but do not record as
# transition (no action taken yet). Just note the reset happened.
