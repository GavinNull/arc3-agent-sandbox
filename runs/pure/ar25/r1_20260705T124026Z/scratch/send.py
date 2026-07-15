"""send.py "cmd1;cmd2;..." — sends commands to driver, prints out.txt, and a
diff vs previous grid snapshot."""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CMD = HERE / "cmd.txt"
OUT = HERE / "out.txt"
GRID = HERE / "grid.json"
PREV = HERE / "prev.json"

prev = None
if PREV.exists():
    prev = json.loads(PREV.read_text())

if GRID.exists():
    PREV.write_text(GRID.read_text())
    prev = json.loads(GRID.read_text())

cmds = sys.argv[1].split(";")
CMD.write_text("\n".join(c.strip() for c in cmds), encoding="utf-8")
t0 = time.time()
while CMD.exists():
    time.sleep(0.05)
    if time.time() - t0 > 120:
        print("TIMEOUT waiting for driver")
        sys.exit(1)
time.sleep(0.2)
print(OUT.read_text(encoding="utf-8"))

if prev is not None and GRID.exists():
    cur = json.loads(GRID.read_text())[-1]
    diffs = []
    for r in range(64):
        for c in range(64):
            if prev[-1][r][c] != cur[r][c]:
                diffs.append((r, c, prev[-1][r][c], cur[r][c]))
    print(f"\nDIFF vs prev: {len(diffs)} cells")
    for d in diffs[:80]:
        print(f"  r{d[0]} c{d[1]}: {d[2]}->{d[3]}")
