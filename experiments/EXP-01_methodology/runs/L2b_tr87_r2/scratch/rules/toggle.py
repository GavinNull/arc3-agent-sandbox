"""ACTION1/ACTION2: 在"当前光标槽位"的5x5工作区内循环切换7种固定图案。
槽位由 gate_shift.slot_index_from_state 决定（与ACTION3/4共享同一光标）。
ACTION1: 图案索引 +1 (mod 7)
ACTION2: 图案索引 -1 (mod 7)，与ACTION1互逆。
7种图案（PATTERNS[i]，5x5=25个值，行优先，取自 rows52-56）通过实测枚举获得，
与该光标槽位左上角列偏移一起使用。
"""
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent))
from gate_shift import SLOTS, slot_index_from_state

PATTERNS = json.load(open(Path(__file__).parent / 'toggle_patterns.json'))
PATTERNS = [tuple(p) for p in PATTERNS]


def _current_pattern_index(grid, c0):
    bits = tuple(grid[r][c] for r in range(52, 57) for c in range(c0, c0 + 5))
    for i, p in enumerate(PATTERNS):
        if p == bits:
            return i
    return None  # unknown pattern (not yet observed)


def predict_toggle(grid, action):
    import copy
    g = copy.deepcopy(grid)
    idx = slot_index_from_state(grid)
    c0, c1 = SLOTS[idx]
    cur = _current_pattern_index(grid, c0)
    if cur is None:
        raise ValueError("current 5x5 pattern not in known PATTERNS table")
    if action == "ACTION1":
        new = (cur + 1) % 7
    elif action == "ACTION2":
        new = (cur - 1) % 7
    else:
        return grid
    bits = PATTERNS[new]
    k = 0
    for r in range(52, 57):
        for c in range(c0, c0 + 5):
            g[r][c] = bits[k]
            k += 1
    return g


def mask(grid):
    idx = slot_index_from_state(grid)
    c0, c1 = SLOTS[idx]
    return {(r, c) for r in range(52, 57) for c in range(c0, c0 + 5)}
