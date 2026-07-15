import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def find15(g):
    return sorted([(r,c) for r in range(64) for c in range(64) if g[r][c]==15])

f = gridenv.reset()
seq = [(9,59),(17,59),(25,59),(31,59),(31,50),(31,41),(31,32),(31,23),(31,14),(31,11),(36,13),(41,15),(46,15)]
for (x,y) in seq:
    f = gridenv.step("ACTION6", x=x, y=y)
g = f.grids[-1]
print("start15", find15(g))

for (x,y) in [(0,1),(3,10),(9,20),(20,20),(33,27)]:
    f = gridenv.step("ACTION6", x=x, y=y)
    g = f.grids[-1]
    print((x,y), "-> 15", find15(g), f.state)
