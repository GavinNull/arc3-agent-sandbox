import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def snap(g):
    return {v: sum(1 for r in range(64) for c in range(64) if g[r][c]==v) for v in range(16)}

f = gridenv.reset()
g = f.grids[-1]
prev = snap(g)
print("start", prev)

for i in range(10):
    f = gridenv.step("ACTION7", x=48, y=15)
    if not f.grids:
        print(i, "GAME OVER", f.state); break
    g = f.grids[-1]
    s = snap(g)
    if s != prev:
        print(i, "CHANGED", s)
    else:
        print(i, "no change")
    prev = s
    if f.state != "NOT_FINISHED":
        print("state", f.state); break
