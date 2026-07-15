import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def row63(g):
    return [c for c in range(64) if g[63][c]!=0]

f = gridenv.reset()
g = f.grids[-1]
print("start row63 nonzero", row63(g))

for i in range(20):
    f = gridenv.step("ACTION6", x=0, y=12)
    if not f.grids:
        print(i, "GAME OVER, no grid", f.state)
        break
    g = f.grids[-1]
    print(i, "row63 nonzero", row63(g), "state", f.state)
    if f.state != "NOT_FINISHED":
        break
