"""静态墙图 + 方块位置模型：predict(state, action) -> next_state

state 表示为 dict:
    {"left": (row, col), "right": (row, col)}   # 方块左上角坐标 (5x5)
不模拟整张 64x64 grid，只跟踪两个方块位置。

墙图来自 initial_grid.json：左半区 11 为墙，右半区 12 为墙，其余(含方块覆盖处)视为可通行。
"""
from __future__ import annotations
import json
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_INIT = json.loads((_HERE / "initial_grid.json").read_text(encoding="utf-8"))
N = 64
BLOCK = 5

# 两种墙色(11/12)对两个方块都视为障碍（已用交叉区域数据验证）。
WALL = [[_INIT[r][c] in (11, 12) for c in range(N)] for r in range(N)]
WALL_LEFT = WALL
WALL_RIGHT = WALL

INIT_LEFT = (49, 19)
INIT_RIGHT = (49, 39)


def _can_place(wall, row, col):
    if row < 0 or col < 0 or row + BLOCK > N or col + BLOCK > N:
        return False
    for r in range(row, row + BLOCK):
        for c in range(col, col + BLOCK):
            if wall[r][c]:
                return False
    return True


def _move(wall, pos, dr, dc):
    r, c = pos
    nr, nc = r + dr, c + dc
    if _can_place(wall, nr, nc):
        return (nr, nc)
    return (r, c)


def predict(state: dict, action: str) -> dict:
    left = state["left"]
    right = state["right"]
    if action == "ACTION1":  # up
        left = _move(WALL_LEFT, left, -BLOCK, 0)
        right = _move(WALL_RIGHT, right, -BLOCK, 0)
    elif action == "ACTION2":  # down
        left = _move(WALL_LEFT, left, BLOCK, 0)
        right = _move(WALL_RIGHT, right, BLOCK, 0)
    elif action == "ACTION3":  # outward: left->left, right->right
        left = _move(WALL_LEFT, left, 0, -BLOCK)
        right = _move(WALL_RIGHT, right, 0, BLOCK)
    elif action == "ACTION4":  # inward: left->right, right->left
        left = _move(WALL_LEFT, left, 0, BLOCK)
        right = _move(WALL_RIGHT, right, 0, -BLOCK)
    elif action == "ACTION5":
        pass  # no-op (unverified)
    else:
        pass  # ACTION6 / unknown: no-op in this model
    return {"left": left, "right": right}


def _connected_components(cells):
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


def state_from_grid(grid) -> dict:
    """按连通分量（而非列切分）识别两个方块，避免跨边界时误判。
    按分量重心的列坐标排序：更靠左的分量视为 left，更靠右的视为 right。
    """
    cells = [(r, c) for r in range(N) for c in range(N) if grid[r][c] == 10]
    comps = _connected_components(cells)
    if len(comps) != 2:
        raise ValueError(f"expected 2 connected blocks, found {len(comps)}")
    comps.sort(key=lambda comp: sum(c for _, c in comp) / len(comp))
    left_comp, right_comp = comps
    lr = min(r for r, c in left_comp); lc = min(c for r, c in left_comp)
    rr = min(r for r, c in right_comp); rc = min(c for r, c in right_comp)
    return {"left": (lr, lc), "right": (rr, rc)}
