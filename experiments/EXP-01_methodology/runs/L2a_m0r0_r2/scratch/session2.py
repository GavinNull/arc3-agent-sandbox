import gridenv
import json
import time
from pathlib import Path

HERE = Path(__file__).parent
LOG = HERE / "history.jsonl"

def record(entry):
    with open(LOG, "a", encoding="utf-8") as fh:
        json.dump(entry, fh)
        fh.write("\n")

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
        out.append((min(g), max(g), min(rs), max(rs)))
    out.sort()
    return out

def grid_diff(g1, g2):
    diffs = []
    for r in range(64):
        row1 = g1[r]; row2 = g2[r]
        for c in range(64):
            if row1[c] != row2[c]:
                diffs.append((r, c, row1[c], row2[c]))
    return diffs

def do(f, action, **kwargs):
    before = f.grids[-1]
    f2 = gridenv.step(action, **kwargs)
    after = f2.grids[-1]
    diffs = grid_diff(before, after)
    blocks = find_blocks(after)
    entry = {
        "t": time.time(), "action": action, "kwargs": kwargs,
        "state": f2.state, "levels_completed": f2.levels_completed,
        "action_count": f2.action_count, "avail": f2.available_actions,
        "num_diffs": len(diffs), "blocks": blocks,
    }
    record(entry)
    print(f"{action} {kwargs} -> diffs={len(diffs)} blocks={blocks} state={f2.state} lvl={f2.levels_completed} ac={f2.action_count}")
    return f2

f = gridenv.reset()
blocks = find_blocks(f.grids[-1])
print("reset blocks", blocks, "avail", f.available_actions)
record({"t": time.time(), "action": "RESET", "kwargs": {}, "state": f.state,
        "levels_completed": f.levels_completed, "action_count": f.action_count,
        "avail": f.available_actions, "num_diffs": None, "blocks": blocks})

# Press ACTION1 (up) many times individually until it stabilizes (0 diff twice)
for a in ["ACTION1", "ACTION3", "ACTION2", "ACTION2", "ACTION4", "ACTION4"]:
    pass

for _ in range(15):
    f = do(f, "ACTION1")

for _ in range(15):
    f = do(f, "ACTION3")

for _ in range(20):
    f = do(f, "ACTION2")

for _ in range(20):
    f = do(f, "ACTION4")

print("done phase2")
