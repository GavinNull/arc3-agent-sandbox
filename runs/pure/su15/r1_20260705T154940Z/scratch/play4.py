import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

f = gridenv.reset()
g = f.grids[-1]
threes = [(r,c) for r in range(64) for c in range(64) if g[r][c]==3]
print(len(threes))
print(threes)
