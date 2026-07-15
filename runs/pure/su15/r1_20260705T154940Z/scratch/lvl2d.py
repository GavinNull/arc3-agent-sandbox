import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def snap(g):
    return {v: sorted([(r,c) for r in range(64) for c in range(64) if g[r][c]==v]) for v in [6,10,11,15]}

f = gridenv.reset()
seq = [(9,59),(17,59),(25,59),(31,59),(31,50),(31,41),(31,32),(31,23),(31,14),(31,11),(36,13),(41,15),(46,15)]
for (x,y) in seq:
    f = gridenv.step("ACTION6", x=x, y=y)
g = f.grids[-1]
s0 = snap(g)

for act in ["ACTION7"]:
    for (x,y,label) in [(2,2,"10"),(6,2,"6"),(10,2,"15"),(14,2,"11"),(31,4,"door11")]:
        f = gridenv.step(act, x=x, y=y)
        g = f.grids[-1]
        s = snap(g)
        diffs = {k:v for k,v in s.items() if v!=s0[k]}
        print(act, label, "diffs:", diffs, "state", f.state, "lvl", f.levels_completed)
        s0 = s
