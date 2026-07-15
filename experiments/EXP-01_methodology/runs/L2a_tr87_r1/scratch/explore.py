import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gridenv

LOG = Path(__file__).resolve().parent / "history.jsonl"


def log_transition(prev_state, action, kwargs, frame):
    entry = {
        "prev_state": prev_state,
        "action": action,
        "kwargs": kwargs,
        "state": frame.state,
        "levels_completed": frame.levels_completed,
        "available_actions": frame.available_actions,
        "action_count": frame.action_count,
        "last_grid": frame.grids[-1],
    }
    with open(LOG, "a", encoding="utf-8") as fh:
        json.dump(entry, fh)
        fh.write("\n")


def grid_summary(grid):
    vals = {}
    for row in grid:
        for v in row:
            vals[v] = vals.get(v, 0) + 1
    return vals


if __name__ == "__main__":
    f = gridenv.reset()
    print("state:", f.state, "levels_completed:", f.levels_completed, "win_levels:", f.win_levels)
    print("available_actions:", f.available_actions)
    print("action_count:", f.action_count)
    print("grid value counts:", grid_summary(f.grids[-1]))
    log_transition(None, "RESET", {}, f)
