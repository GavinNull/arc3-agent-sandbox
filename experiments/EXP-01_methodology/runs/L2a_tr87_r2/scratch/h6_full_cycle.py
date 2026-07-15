"""Confirm the 7-state rotating-template hypothesis for slot0's box, and
extract all 7 templates. Rule: ACTION1 advances a per-slot template index
+1 mod 7; ACTION2 advances -1 mod 7. Verify by pressing ACTION1 x7 from a
fresh reset (should return to the original pattern at press 7), capturing
each of the 7 distinct box contents (rows51-57,cols15-19) as a shape
(color-invariant, cell==5 -> 1) for later legend matching."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gridenv
from util import record_transition, diff_grids

BOX = (51, 15, 7, 5)

def block(grid, r0, c0, h, w):
    return [row[c0:c0+w] for row in grid[r0:r0+h]]

f = gridenv.reset()
prev = f.grids[-1]
templates = [block(prev, *BOX)]  # template index 0 = initial
print("reset count=", f.action_count)

for i in range(7):
    f2 = gridenv.step("ACTION1")
    record_transition(prev, "ACTION1", None, None, f2)
    new = f2.grids[-1]
    b = block(new, *BOX)
    templates.append(b)
    d = diff_grids(prev, new)  # full-grid diff just to check nothing else moved oddly
    print(f"press {i+1}: count={f2.action_count} full_grid_diffs={len(d)} "
          f"levels_completed={f2.levels_completed} state={f2.state}")
    prev = new

print("\nDoes template[7] == template[0] (period-7 confirmed)? ",
      templates[7] == templates[0])

print("\nAll 8 captured box contents (idx0..7), raw values:")
for idx, t in enumerate(templates):
    print(f"idx{idx}:")
    for row in t:
        print("  ", row)
