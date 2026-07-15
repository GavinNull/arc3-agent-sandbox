"""Empirical graph exploration of level state space via DFS in the real env.

Rationale (logged): the static-pixel wall map (value 5) does NOT reliably
predict collisions -- blocks were observed moving straight through regions
that the pixel dump shows as solid '#' (see scratch/notes.md). Falsifying
that hypothesis. Instead of a pixel-based prediction function, we treat the
sequence of *observed* (state, action) -> next_state transitions themselves
as the validated model (every edge here is, by construction, ground truth --
it was literally measured). We do a DFS over the joint (left_block, right_
block) position graph, backtracking with the inverse action after fully
exploring a branch, so each edge is visited a bounded number of times.

We watch f.state / f.levels_completed at every single step (the ground-truth
win signal -- no need to guess it from pixels) and stop immediately if WIN
or level-complete is observed, logging the full path that got us there.
"""
import gridenv
import json
import time
from pathlib import Path

HERE = Path(__file__).parent
LOG = HERE / "dfs_history.jsonl"
NOTES = HERE / "notes.md"

def record(entry):
    with open(LOG, "a", encoding="utf-8") as fh:
        json.dump(entry, fh)
        fh.write("\n")

def note(msg):
    with open(NOTES, "a", encoding="utf-8") as fh:
        fh.write(msg + "\n")
    print(msg)

def find_blocks(grid):
    cells = []
    for r in range(64):
        for c in range(64):
            if grid[r][c] == 10:
                cells.append((r, c))
    if not cells:
        return []
    cols = sorted(set(c for r, c in cells))
    groups = []
    cur = [cols[0]]
    for c in cols[1:]:
        if c - cur[-1] <= 1:
            cur.append(c)
        else:
            groups.append(cur); cur = [c]
    groups.append(cur)
    out = []
    for g in groups:
        gc = set(g)
        rs = [r for r, c in cells if c in gc]
        out.append((min(rs), min(g)))  # (row, col) of top-left
    out.sort()
    return tuple(out)

INV = {"ACTION1": "ACTION2", "ACTION2": "ACTION1", "ACTION3": "ACTION4", "ACTION4": "ACTION3"}
ACTIONS = ["ACTION1", "ACTION2", "ACTION3", "ACTION4"]

MAX_STEPS = 900
step_count = [0]
win_hit = [False]

def do_step(action):
    step_count[0] += 1
    f = gridenv.step(action)
    blocks = find_blocks(f.grids[-1])
    entry = {
        "t": time.time(), "action": action, "state": f.state,
        "levels_completed": f.levels_completed, "action_count": f.action_count,
        "blocks": blocks,
    }
    record(entry)
    return f, blocks

f = gridenv.reset()
start_blocks = find_blocks(f.grids[-1])
note(f"=== DFS explore start {time.ctime()} === start_blocks={start_blocks} avail={f.available_actions}")
record({"t": time.time(), "action": "RESET", "state": f.state,
        "levels_completed": f.levels_completed, "action_count": f.action_count,
        "blocks": start_blocks})

visited = {start_blocks}
path_taken = []  # list of actions from start to current
edges = {}  # (state, action) -> next_state

def check_win(f, action, path):
    if f.state == "WIN" or f.levels_completed > 0:
        note(f"*** WIN/level signal! state={f.state} lvl={f.levels_completed} after action={action} path_len={len(path)}")
        note("path=" + json.dumps(path))
        win_hit[0] = True

def dfs(cur_state, path):
    if win_hit[0] or step_count[0] >= MAX_STEPS:
        return
    for a in ACTIONS:
        if win_hit[0] or step_count[0] >= MAX_STEPS:
            return
        f, new_state = do_step(a)
        check_win(f, a, path + [a])
        if win_hit[0]:
            return
        if new_state == cur_state:
            # no-op / blocked, nothing to undo
            continue
        if new_state in visited:
            # already known; undo immediately
            f2, back_state = do_step(INV[a])
            check_win(f2, INV[a], path + [a, INV[a]])
            if win_hit[0]:
                return
            if back_state != cur_state:
                note(f"WARNING: backtrack mismatch at {cur_state} action {a}: expected {cur_state} got {back_state}")
                cur_state = back_state  # trust reality
            continue
        # new state: recurse
        visited.add(new_state)
        edges[(cur_state, a)] = new_state
        dfs(new_state, path + [a])
        if win_hit[0]:
            return
        # backtrack
        f2, back_state = do_step(INV[a])
        check_win(f2, INV[a], path + [a] + ["..."] + [INV[a]])
        if win_hit[0]:
            return
        if back_state != cur_state:
            note(f"WARNING: backtrack mismatch at {cur_state} action {a}: expected {cur_state} got {back_state}")

dfs(start_blocks, [])

note(f"=== DFS done. steps={step_count[0]} visited={len(visited)} win_hit={win_hit[0]} ===")
Path(HERE / "dfs_edges.json").write_text(
    json.dumps({f"{k[0]}|{k[1]}": v for k, v in edges.items()}, default=str, indent=1),
    encoding="utf-8")
