"""初始探索：reset 并打印初始网格，尝试各个动作看效果。"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import gridenv
from util import grid_to_str, record_transition, diff_grids

f = gridenv.reset()
print("state:", f.state, "levels_completed:", f.levels_completed, "available:", f.available_actions)
grid = f.grids[-1]
print(grid_to_str(grid))

prev = grid
for action in ["ACTION1", "ACTION2", "ACTION3", "ACTION4"]:
    f2 = gridenv.step(action)
    record_transition(prev, action, None, None, f2)
    new_grid = f2.grids[-1]
    d = diff_grids(prev, new_grid)
    print(f"--- after {action}: state={f2.state} diffs={len(d)}")
    for r, c, a, b in d[:20]:
        print(f"  ({r},{c}): {a} -> {b}")
    prev = new_grid
