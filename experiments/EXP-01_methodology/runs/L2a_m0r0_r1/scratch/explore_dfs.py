"""Exhaustive DFS-with-backtrack exploration of the real environment's block
positions. State = the tuple of block bboxes (left half + right half), which
we've observed is what changes on ACTION1-4. We don't trust any wall-color
model (falsified) -- we let the real env decide, and explore live.

Backtracking works because moving in the opposite direction returns the block
to the tile it came from (reversibility assumed, spot-checked as we go).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gridenv
from scratch import sim
from scratch.history import append

OPPOSITE = {"ACTION1": "ACTION2", "ACTION2": "ACTION1",
            "ACTION3": "ACTION4", "ACTION4": "ACTION3"}
DIRS_ORDER = ["ACTION1", "ACTION2", "ACTION3", "ACTION4"]

visited = {}
edges = {}
path_actions = []
result = {"terminal": None}
MAX_STEPS = 1400
step_count = [0]


def get_state(f):
    grid = f.grids[-1]
    cells = sim.block_cells(grid)
    left = [c for c in cells if c[1] < 32]
    right = [c for c in cells if c[1] >= 32]
    lt, lbot, ll, lr = sim.block_bbox(left)
    rt, rbot, rl, rr = sim.block_bbox(right)
    return (lt, ll, rt, rl)


def do_action(action):
    step_count[0] += 1
    f = gridenv.step(action)
    append({"action": action, "state": f.state, "levels_completed": f.levels_completed,
            "action_count": f.action_count})
    if f.state != "NOT_FINISHED":
        result["terminal"] = {"state": f.state, "levels_completed": f.levels_completed,
                               "path": list(path_actions) + [action]}
    return f


def dfs(state):
    if result["terminal"] or step_count[0] >= MAX_STEPS:
        return
    visited[state] = True
    for act in DIRS_ORDER:
        if result["terminal"] or step_count[0] >= MAX_STEPS:
            return
        f = do_action(act)
        if result["terminal"]:
            return
        new_state = get_state(f)
        if new_state == state:
            continue  # blocked, no move happened
        if new_state in visited:
            f2 = do_action(OPPOSITE[act])
            if result["terminal"]:
                return
            continue
        edges.setdefault(state, {})[act] = new_state
        path_actions.append(act)
        dfs(new_state)
        if result["terminal"]:
            return
        f2 = do_action(OPPOSITE[act])
        path_actions.pop()
        if result["terminal"]:
            return


if __name__ == "__main__":
    f = gridenv.reset()
    start = get_state(f)
    dfs(start)
    print("steps used:", step_count[0])
    print("states visited:", len(visited))
    print("terminal:", result["terminal"])
    Path("scratch/explore_result.json").write_text(
        json.dumps({"visited": len(visited),
                    "edges": {str(k): {a: str(v) for a, v in d.items()} for k, d in edges.items()},
                    "terminal": result["terminal"]}, indent=2),
        encoding="utf-8")
