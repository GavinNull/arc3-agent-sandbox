import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

f = gridenv.reset()
g = f.grids[-1]
for r in [7,8,9,10]:
    row = g[r]
    vals = set(row)
    print(r, vals)
    # print columns where not default
