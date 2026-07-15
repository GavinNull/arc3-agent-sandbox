import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def markerpos(g, r0=58,r1=61,c0=0,c1=20):
    cols = set()
    for r in range(r0,r1):
        for c in range(c0,c1):
            if g[r][c]==15:
                cols.add(c)
    return sorted(cols)

def threes(g):
    return [(r,c) for r in range(64) for c in range(64) if g[r][c]==3]

f = gridenv.reset()
g = f.grids[-1]
print("start", markerpos(g), "threes", len(threes(g)))

for x in range(0,15):
    f = gridenv.step("ACTION6", x=x, y=59)
    g = f.grids[-1]
    print("x=",x, "-> marker", markerpos(g), "threes", len(threes(g)), "state", f.state)
    if f.state != "NOT_FINISHED":
        break
