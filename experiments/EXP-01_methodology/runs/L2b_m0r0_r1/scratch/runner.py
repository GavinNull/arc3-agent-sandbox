"""持久化封装：一次进程内执行 reset + 一串动作，把每一步 (before, action, after)
落盘到 scratch/log.jsonl 和 scratch/states/，并打印对象级 diff 摘要。

用法：
    python scratch/runner.py actions.json
    actions.json 内容: 一个列表，例如
    [{"action": "RESET"}, {"action": "ACTION1"}, {"action": "ACTION6", "x": 3, "y": 7}]
    第一个元素若不是 RESET，会自动先做一次隐式 reset()。

也可以直接 import 后调用 run(actions)。
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

import gridenv  # noqa: E402

_STATES = _HERE / "states"
_LOG = _HERE / "log.jsonl"
_STATES.mkdir(exist_ok=True)


def _grid_hash(grid: list) -> str:
    blob = json.dumps(grid, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()[:16]


def _save_grid(grid: list) -> str:
    h = _grid_hash(grid)
    p = _STATES / f"{h}.json"
    if not p.exists():
        p.write_text(json.dumps(grid), encoding="utf-8")
    return h


def _last_grid(frame) -> list:
    return frame.grids[-1]


def diff_summary(before: list, after: list) -> dict:
    """逐格比较，返回变化的格子列表及按值分组的统计。"""
    changes = []
    if len(before) != len(after):
        return {"shape_changed": True, "n_changes": None}
    for r in range(len(before)):
        row_b = before[r]
        row_a = after[r]
        for c in range(len(row_b)):
            if row_b[c] != row_a[c]:
                changes.append({"row": r, "col": c, "from": row_b[c], "to": row_a[c]})
    by_transition: dict = {}
    for ch in changes:
        key = f"{ch['from']}->{ch['to']}"
        by_transition[key] = by_transition.get(key, 0) + 1
    return {
        "n_changes": len(changes),
        "by_transition": by_transition,
        "changes": changes[:200],
    }


def _frame_meta(frame) -> dict:
    return {
        "state": frame.state,
        "levels_completed": frame.levels_completed,
        "win_levels": frame.win_levels,
        "available_actions": frame.available_actions,
        "action_count": frame.action_count,
    }


def _append_log(entry: dict) -> None:
    with open(_LOG, "a", encoding="utf-8") as fh:
        json.dump(entry, fh, ensure_ascii=False)
        fh.write("\n")


def run(actions: list) -> dict:
    results = []
    frame = None
    before_grid = None

    for i, act in enumerate(actions):
        name = act.get("action", "RESET")
        x = act.get("x")
        y = act.get("y")

        if name == "RESET" or frame is None:
            new_frame = gridenv.reset()
        else:
            new_frame = gridenv.step(name, x=x, y=y)

        after_grid = _last_grid(new_frame)
        before_hash = _save_grid(before_grid) if before_grid is not None else None
        after_hash = _save_grid(after_grid)
        d = diff_summary(before_grid, after_grid) if before_grid is not None else {"n_changes": None}

        entry = {
            "i": i,
            "action": name,
            "x": x,
            "y": y,
            "before_hash": before_hash,
            "after_hash": after_hash,
            "diff": d,
            "meta": _frame_meta(new_frame),
        }
        _append_log(entry)
        results.append(entry)

        frame = new_frame
        before_grid = after_grid

    return {"steps": results, "final_meta": _frame_meta(frame) if frame else None}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: python runner.py actions.json", file=sys.stderr)
        sys.exit(1)
    actions_path = Path(sys.argv[1])
    actions = json.loads(actions_path.read_text(encoding="utf-8"))
    out = run(actions)
    print(json.dumps(out, ensure_ascii=False, indent=2))
