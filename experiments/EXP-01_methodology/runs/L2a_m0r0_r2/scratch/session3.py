import gridenv
import json
import time
from pathlib import Path
from collections import Counter

HERE = Path(__file__).parent
LOG = HERE / "history3.jsonl"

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

SYM = {0:'.',5:'#',10:'P',11:'a',12:'b'}
def sym(v):
    return SYM.get(v, '?')

def dump_grid(grid, path):
    lines = []
    cnt = Counter()
    for row in grid:
        cnt.update(row)
    lines.append("value_counts=" + str(sorted(cnt.items())))
    for r in range(64):
        lines.append("".join(sym(v) for v in grid[r]))
    Path(path).write_text("\n".join(lines), encoding="utf-8")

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
dump_grid(f.grids[-1], HERE / "wallmap_ep3.txt")
record({"t": time.time(), "action": "RESET", "kwargs": {}, "state": f.state,
        "levels_completed": f.levels_completed, "action_count": f.action_count,
        "avail": f.available_actions, "num_diffs": None, "blocks": blocks})

import random
random.seed(42)
actions = ["ACTION1","ACTION2","ACTION3","ACTION4"]
for _ in range(60):
    a = random.choice(actions)
    f = do(f, a)

print("done session3")
