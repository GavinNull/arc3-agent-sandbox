import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

f = gridenv.reset()
seq = [(9,59),(17,59),(25,59),(31,59),(31,50),(31,41),(31,32),(31,23),(31,14),(31,11),(36,13),(41,15),(46,15)]
for (x,y) in seq:
    f = gridenv.step("ACTION6", x=x, y=y)
g = f.grids[-1]
zeros = [(r,c) for r in range(63) for c in range(64) if g[r][c]==0]
print("zeros outside row63:", zeros)
allvals = set(v for row in g for v in row)
print("all values present:", allvals)
