"""Logging wrapper around gridenv, per methodology.md discipline #1-3."""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

import gridenv

SCRATCH = Path(__file__).resolve().parent
LOG_PATH = SCRATCH / "log.jsonl"
STATES_DIR = SCRATCH / "states"
STATES_DIR.mkdir(exist_ok=True)

_last_frame = None


def _grid_hash(grid) -> str:
    return hashlib.sha1(json.dumps(grid).encode()).hexdigest()[:16]


def _save_state(grid) -> str:
    h = _grid_hash(grid)
    p = STATES_DIR / f"{h}.json"
    if not p.exists():
        p.write_text(json.dumps(grid), encoding="utf-8")
    return h


def _last_grid(frame):
    return frame.grids[-1]


def _log_entry(entry: dict) -> None:
    with open(LOG_PATH, "a", encoding="utf-8") as fh:
        json.dump(entry, fh)
        fh.write("\n")


def do_reset():
    global _last_frame
    f = gridenv.reset()
    grid = _last_grid(f)
    h = _save_state(grid)
    entry = {
        "t": round(time.time(), 3),
        "kind": "reset",
        "action": None,
        "params": {},
        "before_hash": None,
        "after_hash": h,
        "state": f.state,
        "levels_completed": f.levels_completed,
        "win_levels": f.win_levels,
        "available_actions": f.available_actions,
        "action_count": f.action_count,
        "n_anim_frames": len(f.grids),
    }
    _log_entry(entry)
    _last_frame = f
    return f


def act(action: str, x: int | None = None, y: int | None = None):
    global _last_frame
    before_hash = _save_state(_last_grid(_last_frame)) if _last_frame is not None else None
    f = gridenv.step(action, x=x, y=y)
    grid = _last_grid(f)
    after_hash = _save_state(grid)
    entry = {
        "t": round(time.time(), 3),
        "kind": "step",
        "action": action,
        "params": {"x": x, "y": y},
        "before_hash": before_hash,
        "after_hash": after_hash,
        "state": f.state,
        "levels_completed": f.levels_completed,
        "win_levels": f.win_levels,
        "available_actions": f.available_actions,
        "action_count": f.action_count,
        "n_anim_frames": len(f.grids),
    }
    _log_entry(entry)
    _last_frame = f
    return f


if __name__ == "__main__":
    f = do_reset()
    print("state:", f.state, "levels_completed:", f.levels_completed,
          "win_levels:", f.win_levels, "available_actions:", f.available_actions,
          "action_count:", f.action_count)
