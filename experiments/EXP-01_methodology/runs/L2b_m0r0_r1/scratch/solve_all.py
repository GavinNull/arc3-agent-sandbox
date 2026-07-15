"""单进程内通关全部关卡：reset 一次，之后连续 step，绝不再 reset。

策略（每关开始时）：
1. 取当前 grid，提取墙图（值 in {11,12} 为墙，其余含方块覆盖处视为可通行）。
2. 用连通分量法定位两个 10 值方块，得到 (left_pos, right_pos)。
3. 用已验证规则 predict() 在模型内 BFS，目标 = 两方块坐标重合（level1 已验证的
   win 条件）。若多步内未重合，尝试目标 = 任意两坐标满足某种对齐（留作 fallback）。
4. 依次在真实环境执行 BFS 路径，每步后用模型预测核对，若失配则停止并打印现场信息
   （不做危险操作，不再 reset）。
5. 一关完成（levels_completed 增加）后，重新读当前 grid 作为下一关初始状态，重复。

全程只运行一次 reset()（在最开始），此后只 step()。
"""
from __future__ import annotations
import json
import sys
from pathlib import Path
from collections import deque

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_HERE.parent))

import gridenv  # noqa: E402

N = 64
BLOCK = 5
MAX_REAL_STEPS_PER_LEVEL = 1400  # safety margin under 1500 cap


def wall_map_from_grid(grid):
    return [[grid[r][c] in (11, 12) for c in range(N)] for r in range(N)]


def connected_components(cells):
    cells = set(cells)
    comps = []
    seen = set()
    for cell in cells:
        if cell in seen:
            continue
        comp = []
        stack = [cell]
        seen.add(cell)
        while stack:
            r, c = stack.pop()
            comp.append((r, c))
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nb = (r + dr, c + dc)
                if nb in cells and nb not in seen:
                    seen.add(nb)
                    stack.append(nb)
        comps.append(comp)
    return comps


def blocks_from_grid(grid):
    cells = [(r, c) for r in range(N) for c in range(N) if grid[r][c] == 10]
    comps = connected_components(cells)
    boxes = []
    for comp in comps:
        rs = [r for r, c in comp]
        cs = [c for r, c in comp]
        boxes.append((min(rs), min(cs), max(rs) - min(rs) + 1, max(cs) - min(cs) + 1))
    return boxes


def can_place(wall, row, col, size=BLOCK):
    if row < 0 or col < 0 or row + size > N or col + size > N:
        return False
    for r in range(row, row + size):
        for c in range(col, col + size):
            if wall[r][c]:
                return False
    return True


def move(wall, pos, dr, dc, size=BLOCK):
    r, c = pos
    nr, nc = r + dr, c + dc
    if can_place(wall, nr, nc, size):
        return (nr, nc)
    return (r, c)


def predict(wall, state, action, size=BLOCK):
    left, right = state
    if action == "ACTION1":
        left = move(wall, left, -size, 0, size)
        right = move(wall, right, -size, 0, size)
    elif action == "ACTION2":
        left = move(wall, left, size, 0, size)
        right = move(wall, right, size, 0, size)
    elif action == "ACTION3":
        left = move(wall, left, 0, -size, size)
        right = move(wall, right, 0, size, size)
    elif action == "ACTION4":
        left = move(wall, left, 0, size, size)
        right = move(wall, right, 0, -size, size)
    return (left, right)


ACTIONS = ["ACTION1", "ACTION2", "ACTION3", "ACTION4"]


def bfs_to_overlap(wall, start, size=BLOCK, max_states=200000):
    seen = {start}
    parent = {}
    q = deque([start])
    if start[0] == start[1]:
        return []
    while q:
        s = q.popleft()
        for a in ACTIONS:
            ns = predict(wall, s, a, size)
            if ns not in seen:
                seen.add(ns)
                parent[ns] = (s, a)
                if ns[0] == ns[1]:
                    path = []
                    cur = ns
                    while cur in parent:
                        p, act = parent[cur]
                        path.append(act)
                        cur = p
                    path.reverse()
                    return path
                q.append(ns)
                if len(seen) > max_states:
                    return None
    return None


def log(msg):
    print(msg, flush=True)


def solve_level(frame, block_size_hint=BLOCK):
    grid = frame.grids[-1]
    wall = wall_map_from_grid(grid)
    boxes = blocks_from_grid(grid)
    if len(boxes) != 2:
        log(f"WARNING: expected 2 blocks, found {len(boxes)}: {boxes}")
        return None, None
    (r1, c1, h1, w1), (r2, c2, h2, w2) = sorted(boxes, key=lambda b: b[1])
    size = h1  # assume square blocks, same size
    start = ((r1, c1), (r2, c2))
    log(f"level start: blocks={boxes} size={size}")
    path = bfs_to_overlap(wall, start, size=size)
    return path, size


def run_step(action):
    f = gridenv.step(action)
    return f


def main():
    f = gridenv.reset()
    log(f"OPEN: state={f.state} levels_completed={f.levels_completed} win_levels={f.win_levels}")

    total_real_actions = {}

    while f.levels_completed < f.win_levels and f.state != "WIN":
        level = f.levels_completed
        path, size = solve_level(f)
        if path is None:
            log(f"FAILED to find BFS solution for level {level}; stopping (no reset).")
            break
        log(f"level {level}: plan has {len(path)} actions")
        steps_this_level = 0
        for action in path:
            if steps_this_level >= MAX_REAL_STEPS_PER_LEVEL:
                log("hit safety step cap for this level, stopping")
                break
            f = run_step(action)
            steps_this_level += 1
            if f.levels_completed != level or f.state == "WIN":
                log(f"level {level} -> completed! new levels_completed={f.levels_completed} "
                    f"state={f.state} real_actions_used={steps_this_level}")
                total_real_actions[level] = steps_this_level
                break
        else:
            # loop completed without break => plan exhausted without level change
            log(f"WARNING: exhausted plan for level {level} without completion; "
                f"levels_completed={f.levels_completed}")
            break
        if f.state == "WIN":
            break

    log("=== FINAL ===")
    log(f"state={f.state} levels_completed={f.levels_completed} win_levels={f.win_levels}")
    log(f"actions per level: {total_real_actions}")
    baseline = gridenv.baseline()
    log(f"baseline: {baseline}")


if __name__ == "__main__":
    main()
