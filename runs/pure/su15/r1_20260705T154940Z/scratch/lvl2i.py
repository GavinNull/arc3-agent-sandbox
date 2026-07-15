import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def diff(g1,g2):
    return [(r,c,g1[r][c],g2[r][c]) for r in range(64) for c in range(64) if g1[r][c]!=g2[r][c]]

f = gridenv.reset()
seq = [(9,59),(17,59),(25,59),(31,59),(31,50),(31,41),(31,32),(31,23),(31,14),(31,11),(36,13),(41,15),(46,15)]
for (x,y) in seq:
    f = gridenv.step("ACTION6", x=x, y=y)
g0 = f.grids[-1]

for (x,y) in [(31,4),(31,3),(31,5),(31,6)]:
    f = gridenv.step("ACTION6", x=x, y=y)
    g1 = f.grids[-1]
    d = diff(g0,g1)
    print((x,y), "diff", d, f.state, f.levels_completed)
    g0 = g1
