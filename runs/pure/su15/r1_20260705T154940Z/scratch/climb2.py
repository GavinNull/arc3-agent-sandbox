import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def find15(g):
    return sorted([(r,c) for r in range(64) for c in range(64) if g[r][c]==15])

f = gridenv.reset()
for x in [9,17,25,31]:
    f = gridenv.step("ACTION6", x=x, y=59)
for y in [50,41,32,23,14]:
    f = gridenv.step("ACTION6", x=31, y=y)

for y in [13,12,11,10,9,8,7,6,5]:
    f = gridenv.step("ACTION6", x=31, y=y)
    if not f.grids:
        print(y, "GAME OVER", f.state); break
    g = f.grids[-1]
    print("y=",y,"-> 15s", find15(g), "state", f.state, "levels", f.levels_completed)
    if f.state != "NOT_FINISHED":
        break
