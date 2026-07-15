"""Generic per-level maze model: auto-detect block color/size and wall colors.

Verified rule (level 1, 5x5 blocks, walls=11/12): ACTION1..4 slide both blocks by
block-size cells in a direction; blocked if destination footprint touches a wall
color. ACTION3/4 are horizontally mirrored between the two blocks (block ordered
by column: leftmost block uses direction as-is, rightmost block gets dc negated).
ACTION1/2 (vertical) apply identically to both blocks (no mirroring seen).
Win condition (level 1): the two blocks become column-adjacent / merge into one
connected component of BLOCK_VAL (verified: executing merge path -> levels_completed
incremented from 0 to 1 in real env).
"""
from __future__ import annotations
import json
from collections import deque, Counter
from pathlib import Path

SCRATCH = Path(__file__).resolve().parent
STATES = SCRATCH / "states"

BLOCK_VAL = 10


def load_state(h):
    return json.loads((STATES / f"{h}.json").read_text(encoding="utf-8"))


def detect_wall_vals(grid, block_val=BLOCK_VAL, min_count=100):
    n = len(grid)
    m = len(grid[0])
    counts = Counter(v for row in grid for v in row)
    floor_val = max((v for v in counts if v != block_val), key=lambda v: counts[v])
    walls = set()
    for v, cnt in counts.items():
        if v == block_val or v == floor_val or cnt < min_count:
            continue
        touches_border = any(grid[0][c] == v or grid[n - 1][c] == v for c in range(m)) or \
            any(grid[r][0] == v or grid[r][m - 1] == v for r in range(n))
        if touches_border:
            walls.add(v)
    return walls


def find_blocks(grid, block_val=BLOCK_VAL):
    """Connected components (4-neighbour) of block_val; returns list of bboxes
    (r0,r1,c0,c1) inclusive, sorted by column."""
    n = len(grid)
    m = len(grid[0])
    seen = [[False] * m for _ in range(n)]
    comps = []
    for r in range(n):
        for c in range(m):
            if grid[r][c] == block_val and not seen[r][c]:
                q = deque([(r, c)])
                seen[r][c] = True
                pts = []
                while q:
                    cr, cc = q.popleft()
                    pts.append((cr, cc))
                    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nr, nc = cr + dr, cc + dc
                        if 0 <= nr < n and 0 <= nc < m and not seen[nr][nc] and grid[nr][nc] == block_val:
                            seen[nr][nc] = True
                            q.append((nr, nc))
                rs = [p[0] for p in pts]
                cs = [p[1] for p in pts]
                comps.append((min(rs), max(rs), min(cs), max(cs)))
    comps.sort(key=lambda b: b[2])
    return comps


def block_size(box):
    return box[1] - box[0] + 1  # assume square


def can_move(grid, box, dr, dc, wall_vals, n=64):
    r0, r1, c0, c1 = box
    nr0, nr1, nc0, nc1 = r0 + dr, r1 + dr, c0 + dc, c1 + dc
    if nr0 < 0 or nr1 >= n or nc0 < 0 or nc1 >= n:
        return False
    for r in range(nr0, nr1 + 1):
        for c in range(nc0, nc1 + 1):
            if grid[r][c] in wall_vals:
                return False
    return True


def deltas_for(action, size):
    if action == "ACTION1":
        return (-size, 0), (-size, 0)
    if action == "ACTION2":
        return (size, 0), (size, 0)
    if action == "ACTION3":
        return (0, -size), (0, size)
    if action == "ACTION4":
        return (0, size), (0, -size)
    return (0, 0), (0, 0)


def step_boxes(grid, boxes, action, wall_vals):
    size = block_size(boxes[0])
    dA, dB = deltas_for(action, size)
    out = []
    for box, (dr, dc) in zip(boxes, (dA, dB)):
        if can_move(grid, box, dr, dc, wall_vals):
            out.append((box[0] + dr, box[1] + dr, box[2] + dc, box[3] + dc))
        else:
            out.append(box)
    return tuple(out)


def merged(boxes):
    """True if the two block bboxes are adjacent/overlapping (touching)."""
    if len(boxes) != 2:
        return True
    a, b = boxes
    # touching if column gap <=0 (adjacent or overlapping) and rows overlap
    row_overlap = not (a[1] < b[0] or b[1] < a[0])
    col_gap = max(a[2], b[2]) - min(a[3], b[3])  # not exact; simpler: check adjacency
    a_left, a_right = a[2], a[3]
    b_left, b_right = b[2], b[3]
    touching_cols = (a_right + 1 == b_left) or (b_right + 1 == a_left) or \
        not (a_right < b_left or b_right < a_left)
    return row_overlap and touching_cols


ACTIONS = ["ACTION1", "ACTION2", "ACTION3", "ACTION4"]


def bfs_merge(grid, start_boxes, wall_vals, max_states=300000):
    start = tuple(start_boxes)
    seen = {start: None}
    q = deque([start])
    if merged(list(start)):
        return [], start
    while q:
        cur = q.popleft()
        for act in ACTIONS:
            nxt = step_boxes(grid, cur, act, wall_vals)
            if nxt not in seen:
                seen[nxt] = (cur, act)
                if merged(list(nxt)):
                    path = []
                    node = nxt
                    while seen[node] is not None:
                        prev, a = seen[node]
                        path.append(a)
                        node = prev
                    path.reverse()
                    return path, nxt
                q.append(nxt)
        if len(seen) > max_states:
            break
    return None, None
