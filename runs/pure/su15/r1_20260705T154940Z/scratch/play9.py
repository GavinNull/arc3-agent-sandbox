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
cols = markerpos(g)
print("start", cols, "threes", len(threes(g)))

for i in range(20):
    cx = cols[len(cols)//2] if cols else 5
    f = gridenv.step("ACTION6", x=cx, y=59)
    g = f.grids[-1]
    cols = markerpos(g)
    t = threes(g)
    print(i, "clicked x=",cx, "-> marker cols", cols, "threes", len(t), "state", f.state)
    if f.state != "NOT_FINISHED":
        break
