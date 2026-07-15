import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def find9(g):
    pts=[(r,c) for r in range(64) for c in range(64) if g[r][c]==9]
    if not pts: return None
    rs=[p[0] for p in pts]; cs=[p[1] for p in pts]
    return (min(rs),max(rs),min(cs),max(cs))

f = gridenv.reset()
seq = [(9,59),(17,59),(25,59),(31,59),(31,50),(31,41),(31,32),(31,23),(31,14),(31,11),(36,13),(41,15),(46,15)]
for (x,y) in seq:
    f = gridenv.step("ACTION6", x=x, y=y)
g = f.grids[-1]
print("blob", find9(g))

for i in range(6):
    f = gridenv.step("ACTION7", x=33, y=27)
    if not f.grids:
        print("GAME OVER"); break
    g = f.grids[-1]
    print(i, "blob", find9(g), f.state, f.levels_completed)
