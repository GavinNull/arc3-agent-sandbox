import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def threes(g):
    return sorted([(r,c) for r in range(64) for c in range(64) if g[r][c]==3])

f = gridenv.reset()
g_prev = f.grids[-1]
print("start threes", threes(g_prev))

for i in range(15):
    f = gridenv.step("ACTION6", x=5, y=59)
    g = f.grids[-1]
    t = threes(g)
    print(i, "state", f.state, "levels", f.levels_completed, "actions", f.action_count, "num_threes", len(t))
    if f.state != "NOT_FINISHED":
        print("ENDED", f.state)
        break
    g_prev = g
print("final threes", threes(g_prev))
