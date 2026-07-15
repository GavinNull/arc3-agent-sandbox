"""ACTION3/ACTION4: 移动5槽位间的"门/光标"，槽位列区间:
[15-19, 22-26, 29-33, 36-40, 43-47] (0-indexed列)。
ACTION3: 光标前进一格 (slot index +1 mod 5)。
ACTION4: 光标后退一格 (slot index -1 mod 5)，与ACTION3互逆。
效果：row48-49与row59-60的"门"(值0)出现在当前槽位对应列区间；
      其余列该两行值为3(墙)。
不影响其他行。
"""
SLOTS = [(15, 20), (22, 27), (29, 34), (36, 41), (43, 48)]

def slot_index_from_state(grid):
    for i, (c0, c1) in enumerate(SLOTS):
        if grid[48][c0] == 0:
            return i
    raise ValueError("no open slot found in row 48")

def predict_gate(grid, action):
    import copy
    g = copy.deepcopy(grid)
    idx = slot_index_from_state(grid)
    if action == "ACTION3":
        new_idx = (idx - 1) % 5
    elif action == "ACTION4":
        new_idx = (idx + 1) % 5
    else:
        return grid  # not applicable
    for r in (48, 49, 59, 60):
        for c0, c1 in SLOTS:
            g[r][c] if False else None
        # reset all slot columns to wall(3)/inner(depends on row), then open new slot
    for r in (48, 60):
        for c0, c1 in SLOTS:
            for c in range(c0, c1):
                g[r][c] = 3
        c0, c1 = SLOTS[new_idx]
        for c in range(c0, c1):
            g[r][c] = 0
    for r in (49, 59):
        c0, c1 = SLOTS[idx]
        g[r][c0] = 3
        g[r][c1 - 1] = 3
        c0, c1 = SLOTS[new_idx]
        g[r][c0] = 0
        g[r][c1 - 1] = 0
    return g

def mask():
    cells = set()
    for r in (48, 49, 59, 60):
        for c0, c1 in SLOTS:
            for c in range(c0, c1):
                cells.add((r, c))
    return cells
