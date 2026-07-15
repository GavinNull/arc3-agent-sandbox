import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

f = gridenv.reset()
g = f.grids[-1]
zeros = [(r,c) for r in range(64) for c in range(64) if g[r][c]==0]
print(len(zeros))
# group by row
from collections import defaultdict
byrow = defaultdict(list)
for r,c in zeros:
    byrow[r].append(c)
for r in sorted(byrow):
    print(r, byrow[r])
