"""Press ACTION4 repeatedly, record selector box positions until wrap."""
import json
from send import send
from solver2 import to_grid, runs

def selbox(grid):
    # find topmost 0-run
    for r in range(64):
        rs = [x for x in runs(grid, r, grid[r][0]) if grid[r][x[0]] == 0]
        if rs:
            return (r, rs[0][0])
    return None

seen = []
for k in range(16):
    r = send([["step", "ACTION4", "full"]])[0]
    g = to_grid(r)
    b = selbox(g)
    if b in seen:
        print("wrapped; stops:", seen)
        break
    seen.append(b)
    print(k, b)
