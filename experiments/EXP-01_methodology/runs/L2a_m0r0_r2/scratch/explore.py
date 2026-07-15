import gridenv
import json
from pathlib import Path

LOG = Path(__file__).parent / "history.jsonl"

def grid_diff(g1, g2):
    diffs = []
    for r in range(len(g1)):
        for c in range(len(g1[0])):
            if g1[r][c] != g2[r][c]:
                diffs.append((r, c, g1[r][c], g2[r][c]))
    return diffs

def record(entry):
    with open(LOG, "a", encoding="utf-8") as fh:
        json.dump(entry, fh)
        fh.write("\n")

def try_action(f_before, action, **kwargs):
    f_after = gridenv.step(action, **kwargs)
    diffs = grid_diff(f_before.grids[-1], f_after.grids[-1])
    entry = {
        "action": action,
        "kwargs": kwargs,
        "state": f_after.state,
        "levels_completed": f_after.levels_completed,
        "action_count": f_after.action_count,
        "num_diffs": len(diffs),
        "diffs_sample": diffs[:20],
    }
    record(entry)
    print(action, kwargs, "-> diffs:", len(diffs), "state:", f_after.state, "lvl:", f_after.levels_completed)
    return f_after

if __name__ == "__main__":
    f = gridenv.reset()
    print("available_actions", f.available_actions)
    for a in ["ACTION1", "ACTION2", "ACTION3", "ACTION4", "ACTION5"]:
        f = try_action(f, a)
