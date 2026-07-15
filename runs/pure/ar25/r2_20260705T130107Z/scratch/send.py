"""send.py '[["ACTION1"],["ACTION6",3,7]]' [--diff] — send commands, print result.

Prints state line per result and the final grid (hex rows, downsampled unless --full).
--diff: show cells changed vs previous printed grid (stored in last_grid.json).
"""
import json, sys, time
from pathlib import Path

WS = Path(__file__).parent
CMD = WS / "cmd"; OUT = WS / "out"
CMD.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)

cmds = json.loads(sys.argv[1])
flags = set(sys.argv[2:])
n = max([int(p.stem) for p in CMD.glob("*.json")] + [0]) + 1
name = "%04d.json" % n
(CMD / name).write_text(json.dumps({"cmds": cmds}), encoding="utf-8")
outp = OUT / name
for _ in range(600):
    if outp.exists():
        break
    time.sleep(0.1)
res = json.loads(outp.read_text(encoding="utf-8"))
if not res.get("ok"):
    print("ERROR:", res.get("error")); sys.exit(1)
for i, r in enumerate(res["results"]):
    print(f"[{i}] state={r['state']} levels={r['levels']}/{r['win_levels']} avail={r['avail']} count={r['count']} nframes={r['nframes']}")
grid = res["results"][-1]["grid"]
last_p = WS / "last_grid.json"
if "--diff" in flags and last_p.exists():
    old = json.loads(last_p.read_text())
    changes = []
    for y in range(64):
        for x in range(64):
            if old[y][x] != grid[y][x]:
                changes.append((x, y, old[y][x], grid[y][x]))
    print(f"{len(changes)} cells changed")
    for c in changes[:200]:
        print("  x=%d y=%d %s->%s" % c)
else:
    for row in grid:
        print(row)
last_p.write_text(json.dumps(grid), encoding="utf-8")
