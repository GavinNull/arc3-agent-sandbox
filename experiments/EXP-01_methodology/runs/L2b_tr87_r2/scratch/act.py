"""记录基础设施：唯一的真实环境交互入口。

用法：
    from act import do_reset, do_step
    f = do_reset()
    f = do_step("ACTION1")
    f = do_step("ACTION6", x=3, y=7)
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gridenv  # noqa: E402

_ROOT = Path(__file__).resolve().parent
_LOG = _ROOT / "log.jsonl"
_STATES = _ROOT / "states"
_STATES.mkdir(exist_ok=True)

_last_grid = None


def _grid_hash(grid) -> str:
    return hashlib.sha256(json.dumps(grid).encode("utf-8")).hexdigest()[:16]


def _save_state(grid) -> str:
    h = _grid_hash(grid)
    p = _STATES / f"{h}.json"
    if not p.exists():
        p.write_text(json.dumps(grid), encoding="utf-8")
    return h


def _log(entry: dict) -> None:
    with open(_LOG, "a", encoding="utf-8") as fh:
        json.dump(entry, fh, ensure_ascii=False)
        fh.write("\n")


def _record(action: str, params: dict, f) -> None:
    global _last_grid
    before_grid = _last_grid
    after_grid = f.grids[-1]
    before_hash = _save_state(before_grid) if before_grid is not None else None
    after_hash = _save_state(after_grid)
    _log({
        "t": round(time.time(), 3),
        "action": action,
        "params": params,
        "before_hash": before_hash,
        "after_hash": after_hash,
        "n_anim_frames": len(f.grids),
        "state": f.state,
        "levels_completed": f.levels_completed,
        "action_count": f.action_count,
        "available_actions": f.available_actions,
    })
    _last_grid = after_grid


def do_reset():
    global _last_grid
    f = gridenv.reset()
    _last_grid = None
    _record("RESET", {}, f)
    return f


def do_step(action: str, x: int | None = None, y: int | None = None):
    params = {}
    if x is not None:
        params["x"] = x
    if y is not None:
        params["y"] = y
    f = gridenv.step(action, x=x, y=y)
    _record(action, params, f)
    return f
