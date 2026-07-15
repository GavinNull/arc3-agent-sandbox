import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def diff(g1,g2):
    return sum(1 for r in range(64) for c in range(64) if g1[r][c]!=g2[r][c])

f = gridenv.reset()
seq = [(9,59),(17,59),(25,59),(31,59),(31,50),(31,41),(31,32),(31,23),(31,14),(31,11),(36,13),(41,15),(46,15)]
for (x,y) in seq:
    f = gridenv.step("ACTION6", x=x, y=y)
g_prev = f.grids[-1]
print("level", f.levels_completed)

results=[]
for y in range(32,64,6):
    for x in range(0,64,6):
        f = gridenv.step("ACTION6", x=x, y=y)
        if not f.grids:
            print("GAME OVER at", x,y); break
        g = f.grids[-1]
        d = diff(g_prev,g)
        if d>2:  # more than just counter tick
            results.append((x,y,d))
        g_prev = g
        if f.state != "NOT_FINISHED":
            print("STATE", f.state, x, y); break
    else:
        continue
    break

print("interesting", results)
print("final level", f.levels_completed, "actions", f.action_count)
