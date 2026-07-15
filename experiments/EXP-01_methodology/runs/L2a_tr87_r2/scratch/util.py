"""共享工具：状态记录、网格打印、预测函数校验。"""
from __future__ import annotations

import json
from pathlib import Path

SCRATCH = Path(__file__).resolve().parent
HISTORY = SCRATCH / "history.jsonl"


def grid_to_str(grid) -> str:
    return "\n".join("".join(str(c) for c in row) for row in grid)


def record_transition(prev_state, action, x, y, frame) -> None:
    entry = {
        "prev_grid": prev_state,
        "action": action,
        "x": x,
        "y": y,
        "next_grid": frame.grids[-1],
        "result_state": frame.state,
        "levels_completed": frame.levels_completed,
        "action_count": frame.action_count,
    }
    with open(HISTORY, "a", encoding="utf-8") as fh:
        json.dump(entry, fh)
        fh.write("\n")


def load_history():
    if not HISTORY.exists():
        return []
    out = []
    with open(HISTORY, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def diff_grids(g1, g2):
    diffs = []
    for r in range(len(g1)):
        for c in range(len(g1[r])):
            if g1[r][c] != g2[r][c]:
                diffs.append((r, c, g1[r][c], g2[r][c]))
    return diffs
