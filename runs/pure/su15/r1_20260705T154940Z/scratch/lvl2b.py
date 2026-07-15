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
print("start", s0)

# click on each block precisely with a small nudge (delta 1-2) to test movement, one at a time from same start (need reset between? can't since would lose level1 progress)
tests = [(2,2, "click near 10-block"), (6,2,"click near 6-block"), (10,2,"click near 15-block"),(14,2,"click near 11-block")]
for (x,y,label) in tests:
    f = gridenv.step("ACTION6", x=x, y=y)
    g = f.grids[-1]
    s = snap(g)
    diffs = {k:v for k,v in s.items() if v!=s0[k]}
    print(label, "diffs:", diffs, "state", f.state)
    s0 = s
