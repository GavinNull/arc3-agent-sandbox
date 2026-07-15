"""Thin logging wrapper around gridenv. All interaction MUST go through act()/do_reset()."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import gridenv

SCRATCH = Path(__file__).resolve().parent
STATES = SCRATCH / "states"
STATES.mkdir(exist_ok=True)
LOG = SCRATCH / "log.jsonl"

_last_frame = None  # Frame object from last call


def _hash_grid(grid) -> str:
    return hashlib.sha256(json.dumps(grid).encode()).hexdigest()[:16]


def _save_state(grid) -> str:
    h = _hash_grid(grid)
    p = STATES / f"{h}.json"
    if not p.exists():
        p.write_text(json.dumps(grid))
    return h


def _frame_summary(f):
    return {
        "state": f.state,
        "levels_completed": f.levels_completed,
        "win_levels": f.win_levels,
        "available_actions": f.available_actions,
        "action_count": f.action_count,
        "grid_hash": _save_state(f.grids[-1]),
        "n_anim_frames": len(f.grids),
    }


def _log(entry: dict):
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


def do_reset():
    global _last_frame
    before = _frame_summary(_last_frame) if _last_frame is not None else None
    f = gridenv.reset()
    _last_frame = f
    after = _frame_summary(f)
    _log({"t": None, "action": "RESET", "params": {}, "before": before, "after": after})
    return f


def act(action: str, **params):
    global _last_frame
    before = _frame_summary(_last_frame) if _last_frame is not None else None
    f = gridenv.step(action, **params)
    _last_frame = f
    after = _frame_summary(f)
    entry = {"t": None, "action": action, "params": params, "before": before, "after": after}
    _log(entry)
    return f
