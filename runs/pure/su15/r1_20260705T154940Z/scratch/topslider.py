import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def topmarker(g):
    cols=set()
    for r in range(4,7):
        for c in range(64):
            if g[r][c]==15:
                cols.add(c)
    return sorted(cols)

f = gridenv.reset()
g = f.grids[-1]
print("start top", topmarker(g))
# try small step increments near current position 30-32
for x in [33,35,37,39,25,23,21,19]:
    f = gridenv.step("ACTION6", x=x, y=5)
    g = f.grids[-1]
    print("x=",x,"-> top", topmarker(g), f.state)
