"""Thin logging wrapper around gridenv. All interaction goes through act()/do_reset()."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import gridenv

_HERE = Path(__file__).resolve().parent
_STATES = _HERE / "states"
_LOG = _HERE / "log.jsonl"
_STATES.mkdir(parents=True, exist_ok=True)


def _grid_hash(grid) -> str:
    return hashlib.sha1(json.dumps(grid).encode()).hexdigest()[:16]


def _save_state(grid) -> str:
    h = _grid_hash(grid)
    p = _STATES / f"{h}.json"
    if not p.exists():
        p.write_text(json.dumps(grid))
    return h


def _last_grid(frame):
    return frame.grids[-1]


def _log_transition(action, params, before_frame, after_frame):
    before_grid = _last_grid(before_frame) if before_frame is not None else None
    after_grid = _last_grid(after_frame)
    entry = {
        "action": action,
        "params": params,
        "before_hash": _save_state(before_grid) if before_grid is not None else None,
        "after_hash": _save_state(after_grid),
        "n_animation_frames": len(after_frame.grids),
        "state": after_frame.state,
        "levels_completed": after_frame.levels_completed,
        "available_actions": after_frame.available_actions,
        "action_count": after_frame.action_count,
    }
    with _LOG.open("a") as f:
        f.write(json.dumps(entry) + "\n")


_last_frame = None


def do_reset():
    global _last_frame
    f = gridenv.reset()
    _log_transition("RESET", {}, None, f)
    _last_frame = f
    return f


def act(action, **params):
    global _last_frame
    before = _last_frame
    f = gridenv.step(action, **params)
    _log_transition(action, params, before, f)
    _last_frame = f
    return f
