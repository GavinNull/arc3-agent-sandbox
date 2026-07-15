import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def snap(g):
    return {v: sum(1 for r in range(64) for c in range(64) if g[r][c]==v) for v in range(16)}

f = gridenv.reset()
g = f.grids[-1]
print("start", snap(g))

f = gridenv.step("ACTION7", x=48, y=15)
if f.grids:
    g2 = f.grids[-1]
    print("after ACTION7 on blob", snap(g2), f.state, f.action_count)
else:
    print("GAME OVER", f.state)
