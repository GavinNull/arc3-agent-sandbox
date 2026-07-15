"""Interactive exploration helper: run one action, log full before/after grids,
and print a diff summary so we can inspect what changed."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gridenv

LOG = Path(__file__).resolve().parent / "history.jsonl"


def grid_diff(before, after):
    diffs = []
    for r in range(64):
        for c in range(64):
            if before[r][c] != after[r][c]:
                diffs.append((r, c, before[r][c], after[r][c]))
    return diffs


def run(action, x=None, y=None):
    # need previous grid; read last entry in log if exists, else from a side file
    prev_path = Path(__file__).resolve().parent / "last_grid.json"
    before = json.loads(prev_path.read_text(encoding="utf-8")) if prev_path.exists() else None

    kwargs = {}
    if x is not None:
        kwargs["x"] = x
    if y is not None:
        kwargs["y"] = y
    f = gridenv.step(action, **kwargs)
    after = f.grids[-1]

    entry = {
        "action": action, "x": x, "y": y,
        "state": f.state, "levels_completed": f.levels_completed,
        "available_actions": f.available_actions,
        "action_count": f.action_count,
        "num_frames": len(f.grids),
    }
    if before is not None:
        diffs = grid_diff(before, after)
        entry["num_diff_cells"] = len(diffs)
        entry["diffs_sample"] = diffs[:40]
    else:
        entry["num_diff_cells"] = None

    with open(LOG, "a", encoding="utf-8") as fh:
        json.dump(entry, fh)
        fh.write("\n")

    prev_path.write_text(json.dumps(after), encoding="utf-8")
    print(json.dumps(entry, indent=2))


if __name__ == "__main__":
    action = sys.argv[1]
    x = int(sys.argv[2]) if len(sys.argv) > 2 else None
    y = int(sys.argv[3]) if len(sys.argv) > 3 else None
    run(action, x, y)
