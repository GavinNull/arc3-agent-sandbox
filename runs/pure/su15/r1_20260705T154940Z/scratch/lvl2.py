import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def find15(g):
    return sorted([(r,c) for r in range(64) for c in range(64) if g[r][c]==15])
def find9(g):
    pts=[(r,c) for r in range(64) for c in range(64) if g[r][c]==9]
    if not pts: return None
    rs=[p[0] for p in pts]; cs=[p[1] for p in pts]
    return (min(rs),max(rs),min(cs),max(cs))

# redo level1 solution then continue into level2
f = gridenv.reset()
seq = [(9,59),(17,59),(25,59),(31,59),(31,50),(31,41),(31,32),(31,23),(31,14),(31,11),(36,13),(41,15),(46,15)]
for (x,y) in seq:
    f = gridenv.step("ACTION6", x=x, y=y)

print("level", f.levels_completed)
g = f.grids[-1]
print("cursor", find15(g), "blob", find9(g))

# now try move toward blob center (33,27), through the door at col30-33,row3-6
seq2 = [(10,2),(19,2),(28,2)]
for (x,y) in seq2:
    f = gridenv.step("ACTION6", x=x, y=y)
    if not f.grids:
        print((x,y),"GAME OVER"); break
    g = f.grids[-1]
    print((x,y),"-> cursor", find15(g), "state", f.state, "lvl", f.levels_completed)
