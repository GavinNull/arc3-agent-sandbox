"""Diagnostic: reset, toggle slot0 (ACTION1), move to slot1, toggle slot1
(ACTION1), move back to slot0. After EACH step print a diff restricted to
slot0's box (rows51-57, cols15-19) and slot1's box (rows51-57, cols22-26)
so we can see whether ACTION1 on slot1 also silently touches slot0's box
(or vice versa) -- testing whether toggle affects only the highlighted
slot or all slots."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gridenv
from util import record_transition, diff_grids
from predict import find_highlight_slot

SLOT0 = (51, 15, 7, 5)
SLOT1 = (51, 22, 7, 5)

def block(grid, r0, c0, h, w):
    return [row[c0:c0+w] for row in grid[r0:r0+h]]

f = gridenv.reset()
prev = f.grids[-1]
print("reset slot=", find_highlight_slot(prev))

def step(action):
    global prev
    b0_before = block(prev, *SLOT0)
    b1_before = block(prev, *SLOT1)
    f2 = gridenv.step(action)
    record_transition(prev, action, None, None, f2)
    new = f2.grids[-1]
    b0_after = block(new, *SLOT0)
    b1_after = block(new, *SLOT1)
    d0 = diff_grids(b0_before, b0_after)
    d1 = diff_grids(b1_before, b1_after)
    print(f"{action}: count={f2.action_count} slot={find_highlight_slot(new)} "
          f"slot0_box_diffs={len(d0)} slot1_box_diffs={len(d1)} "
          f"levels_completed={f2.levels_completed} state={f2.state}")
    prev = new
    return f2

step("ACTION1")   # toggle slot0
step("ACTION4")   # move to slot1
step("ACTION1")   # toggle slot1
step("ACTION3")   # move back to slot0

b0_before = block(prev, *SLOT0)
f2 = gridenv.step("ACTION1")   # toggle slot0 again (count5)
record_transition(prev, "ACTION1", None, None, f2)
new = f2.grids[-1]
b0_after = block(new, *SLOT0)
d = diff_grids(b0_before, b0_after)
print(f"ACTION1 (2nd toggle slot0): count={f2.action_count} slot0_box_diffs={len(d)}")
for r, c, a, b in d:
    print("  local(r,c)=", r, c, "before=", a, "after=", b)
prev = new

