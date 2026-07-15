"""Press ACTION1 repeatedly on current slot, record glyph bitmaps until cycle repeats."""
import json
from pathlib import Path
from send import send

SCR = Path(__file__).resolve().parent
COLS = (15, 22, 29, 36, 43)

def to_grid(res):
    return [[int(ch, 16) for ch in line] for line in res["full"]]

def bitmap(grid, r0, c0, ink):
    return tuple(tuple(1 if grid[r][c] == ink else 0 for c in range(c0, c0+5)) for r in range(r0, r0+5))

def show(bm):
    return ["".join("#" if v else "." for v in row) for row in bm]

def slot_bm(grid, i):
    return bitmap(grid, 52, COLS[i], 5)

seen = []
for k in range(13):
    res = send([["step", "ACTION1", "full"]])[0]
    if "error" in res:
        print(res); break
    g = to_grid(res)
    bm = slot_bm(g, 0)
    if bm in seen:
        print(f"cycle length {len(seen)} (repeat at press {k})")
        break
    seen.append(bm)
    print(f"press {k}: state={res['state']} levels={res['levels']}")
    for line in show(bm):
        print("   ", line)
