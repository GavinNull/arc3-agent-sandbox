import gridenv
import json
import time
from pathlib import Path
from collections import Counter

HERE = Path(__file__).parent
LOG = HERE / "history.jsonl"
NOTES = HERE / "notes.md"

def record(entry):
    with open(LOG, "a", encoding="utf-8") as fh:
        json.dump(entry, fh)
        fh.write("\n")

def note(msg):
    with open(NOTES, "a", encoding="utf-8") as fh:
        fh.write(msg + "\n")
    print(msg)

def grid_diff(g1, g2):
    diffs = []
    for r in range(64):
        row1 = g1[r]; row2 = g2[r]
        for c in range(64):
            if row1[c] != row2[c]:
                diffs.append((r, c, row1[c], row2[c]))
    return diffs

SYM = {0:'.',5:'#',10:'P',11:'a',12:'b'}
def sym(v):
    return SYM.get(v, chr(65+v) if v<16 else '?')

def dump_grid(grid, path):
    lines = []
    cnt = Counter()
    for row in grid:
        cnt.update(row)
    lines.append("value_counts=" + str(sorted(cnt.items())))
    for r in range(64):
        lines.append("".join(sym(v) for v in grid[r]))
    Path(path).write_text("\n".join(lines), encoding="utf-8")

def do(f, action, **kwargs):
    before = f.grids[-1]
    f2 = gridenv.step(action, **kwargs)
    after = f2.grids[-1]
    diffs = grid_diff(before, after)
    entry = {
        "t": time.time(), "action": action, "kwargs": kwargs,
        "state": f2.state, "levels_completed": f2.levels_completed,
        "action_count": f2.action_count, "avail": f2.available_actions,
        "num_diffs": len(diffs), "diffs": diffs[:400],
    }
    record(entry)
    print(f"{action} {kwargs} -> diffs={len(diffs)} state={f2.state} lvl={f2.levels_completed} ac={f2.action_count}")
    return f2

note(f"=== session start {time.ctime()} ===")
f = gridenv.reset()
note(f"reset: state={f.state} lvl={f.levels_completed} avail={f.available_actions} action_count={f.action_count}")
dump_grid(f.grids[-1], HERE / "level1_reset.txt")

# Press each action several times in isolation, resetting model understanding via repeats,
# to see consistent deltas / wall-blocking behavior.
for a in ["ACTION1","ACTION2","ACTION3","ACTION4"]:
    for i in range(3):
        f = do(f, a)
    dump_grid(f.grids[-1], HERE / f"after_{a}_x3.txt")

note("=== phase1 done ===")
