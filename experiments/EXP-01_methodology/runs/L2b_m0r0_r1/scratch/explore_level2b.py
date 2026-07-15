"""继续侦察第2关：值 8 到底是墙还是可通行纹理？用真实 step 观察方块能否穿过。
一次性抛弃进程，不影响后续正式通关。
"""
from __future__ import annotations
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))
import gridenv  # noqa: E402
sys.path.insert(0, str(_HERE))
import solve_all as S  # noqa: E402

LEVEL1_SOLUTION = ['ACTION1', 'ACTION3', 'ACTION1', 'ACTION3', 'ACTION1', 'ACTION1', 'ACTION1',
                   'ACTION4', 'ACTION1', 'ACTION1', 'ACTION1', 'ACTION1', 'ACTION4', 'ACTION4',
                   'ACTION4', 'ACTION4', 'ACTION2', 'ACTION4', 'ACTION2']

f = gridenv.reset()
for a in LEVEL1_SOLUTION:
    f = gridenv.step(a)
print("entered level", f.levels_completed, f.state)

boxes = S.blocks_from_grid(f.grids[-1])
print("start boxes", boxes)

for i in range(8):
    f = gridenv.step("ACTION2")
    boxes = S.blocks_from_grid(f.grids[-1])
    print(i, "after ACTION2 boxes=", boxes, "state=", f.state, "levels_completed=", f.levels_completed)
