"""一次性进程：reset -> 用已知的第1关解法推进到第2关 -> 分析第2关迷宫结构。
不追求过关，只做侦察（该进程结束后 wrapper 消失，不影响后续真正的通关尝试）。
"""
from __future__ import annotations
import sys
import json
from pathlib import Path
from collections import deque

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))
import gridenv  # noqa: E402
sys.path.insert(0, str(_HERE))
import solve_all as S  # noqa: E402

LEVEL1_SOLUTION = ['ACTION1', 'ACTION3', 'ACTION1', 'ACTION3', 'ACTION1', 'ACTION1', 'ACTION1',
                   'ACTION4', 'ACTION1', 'ACTION1', 'ACTION1', 'ACTION1', 'ACTION4', 'ACTION4',
                   'ACTION4', 'ACTION4', 'ACTION2', 'ACTION4', 'ACTION2']

f = gridenv.reset()
print("opened", f.levels_completed)
for a in LEVEL1_SOLUTION:
    f = gridenv.step(a)
print("after level0 solution:", f.levels_completed, f.state)

grid = f.grids[-1]
wall = S.wall_map_from_grid(grid)
boxes = S.blocks_from_grid(grid)
print("boxes", boxes)

# print ascii maps for both halves
def show(g, r0, r1, c0, c1):
    for r in range(r0, r1):
        row = ''
        for c in range(c0, c1):
            v = g[r][c]
            row += {5: '.', 10: 'B', 11: '#', 12: '%'}.get(v, str(v))
        print(f'{r:2d} {row}')

print("LEFT HALF")
show(grid, 0, 64, 0, 32)
print("RIGHT HALF")
show(grid, 0, 64, 32, 64)

# check value set
vals = set()
for row in grid:
    vals.update(row)
print("values", sorted(vals))

# BFS reachable state space, track min distance between block positions (manhattan / diag)
(r1_, c1_, h1, w1), (r2_, c2_, h2, w2) = sorted(boxes, key=lambda b: b[1])
size = h1
start = ((r1_, c1_), (r2_, c2_))
seen = {start}
q = deque([start])
best = None
best_dist = abs(start[0][0]-start[1][0]) + abs(start[0][1]-start[1][1])
count = 0
while q:
    s = q.popleft()
    count += 1
    for a in S.ACTIONS:
        ns = S.predict(wall, s, a, size)
        if ns not in seen:
            seen.add(ns)
            d = abs(ns[0][0]-ns[1][0]) + abs(ns[0][1]-ns[1][1])
            if best is None or d < best_dist:
                best_dist = d
                best = ns
            q.append(ns)
print("reachable states", len(seen), "explored", count)
print("min manhattan distance between blocks achieved:", best_dist, "at", best)
overlaps = [k for k in seen if k[0] == k[1]]
print("overlap count", len(overlaps))
adjacent_touch = [k for k in seen if abs(k[0][0]-k[1][0]) < size and abs(k[0][1]-k[1][1]) < size]
print("touching/overlapping (bbox intersect) count", len(adjacent_touch))
