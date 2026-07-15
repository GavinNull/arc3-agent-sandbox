"""对单个动作连续按多次，观察其效果范围与是否收敛/循环。"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import gridenv
from util import grid_to_str, diff_grids

ACTION = sys.argv[1] if len(sys.argv) > 1 else "ACTION1"
N = int(sys.argv[2]) if len(sys.argv) > 2 else 10

f = gridenv.reset()
prev = f.grids[-1]
seen = {}
for i in range(N):
    f = gridenv.step(ACTION)
    new = f.grids[-1]
    d = diff_grids(prev, new)
    key = tuple(sorted((r, c) for r, c, a, b in d))
    print(f"step {i+1}: state={f.state} ndiffs={len(d)} repeat_of={seen.get(key)}")
    if key not in seen:
        seen[key] = i + 1
        for r, c, a, b in d:
            print(f"   ({r},{c}): {a}->{b}")
    prev = new
