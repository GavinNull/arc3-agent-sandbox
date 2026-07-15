import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def find15(g):
    return sorted([(r,c) for r in range(64) for c in range(64) if g[r][c]==15])

f = gridenv.reset()
g = f.grids[-1]
print("start 15s", find15(g))

pts = [(17,46),(20,43),(25,38),(28,35),(35,28),(40,23)]
for (x,y) in pts:
    f = gridenv.step("ACTION6", x=x, y=y)
    if not f.grids:
        print((x,y), "GAME OVER"); break
    g = f.grids[-1]
    print((x,y), "-> 15s", find15(g), f.state, f.action_count)
