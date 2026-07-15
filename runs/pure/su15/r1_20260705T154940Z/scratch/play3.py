import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

f = gridenv.reset()
g = f.grids[-1]

def printrow(r, lo, hi):
    print(r, [ (c,g[r][c]) for c in range(lo,hi) ])

for r in [4,5,6]:
    printrow(r, 25, 45)
for r in [58,59,60]:
    printrow(r, 0, 15)
for r in range(10,20):
    printrow(r, 44, 55)
