"""Reverse-engineer the real ACTION1/ACTION2 toggle rule on slot0.
Phase A: reset, press ACTION1 x8 (no other actions), record exact diff
(local coords within slot0 box, rows51-57 cols15-19) at each press.
Phase B: reset again, press ACTION2 x8 alone, same recording.
Phase C: reset again, alternate ACTION1/ACTION2 x8, same recording.
For each press, print the local diff set as sorted (row,col) offsets, so we
can compare masks across presses/action_count by eye and detect cycle
length / action_count-dependence. No full grids printed."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gridenv
from util import record_transition, diff_grids

BOX = (51, 15, 7, 5)  # slot0 box: row0,col0,h,w

def block(grid, r0, c0, h, w):
    return [row[c0:c0+w] for row in grid[r0:r0+h]]

def run_phase(name, actions):
    f = gridenv.reset()
    prev = f.grids[-1]
    print(f"=== {name} === reset count={f.action_count}")
    for i, action in enumerate(actions):
        b_before = block(prev, *BOX)
        f2 = gridenv.step(action)
        record_transition(prev, action, None, None, f2)
        new = f2.grids[-1]
        b_after = block(new, *BOX)
        d = diff_grids(b_before, b_after)
        mask = sorted((r, c) for r, c, _, _ in d)
        print(f"  press {i+1} ({action}): count={f2.action_count} "
              f"n={len(mask)} mask={mask} levels_completed={f2.levels_completed} "
              f"state={f2.state}")
        prev = new
        if f2.state != "NOT_FINISHED" or f2.levels_completed > 0:
            print("  *** SIGNAL ***")
            return

run_phase("Phase A: ACTION1 x8 on slot0", ["ACTION1"] * 8)
run_phase("Phase B: ACTION2 x8 on slot0", ["ACTION2"] * 8)
run_phase("Phase C: alternate ACTION1/ACTION2 x8", ["ACTION1", "ACTION2"] * 4)
