import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def diff(g1, g2):
    return sum(1 for r in range(64) for c in range(64) if g1[r][c]!=g2[r][c])

f = gridenv.reset()
g_prev = f.grids[-1]

results = []
for y in range(0,64,6):
    for x in range(0,64,6):
        f = gridenv.step("ACTION6", x=x, y=y)
        if f.grids:
            g = f.grids[-1]
            d = diff(g_prev, g)
            if d>0:
                results.append((x,y,d,f.state))
            g_prev = g
        if f.state != "NOT_FINISHED":
            print("STATE CHANGED", f.state, x, y)
            break
    if f.state != "NOT_FINISHED":
        break
print("total actions", f.action_count)
print("interesting clicks:")
for r in results:
    print(r)
