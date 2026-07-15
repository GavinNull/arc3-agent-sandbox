import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def markerpos(g, r0=58,r1=61,c0=0,c1=15):
    cols = set()
    for r in range(r0,r1):
        for c in range(c0,c1):
            if g[r][c]==15:
                cols.add(c)
    return sorted(cols)

def topmarkerpos(g):
    cols=set()
    for r in range(4,7):
        for c in range(64):
            if g[r][c]==15:
                cols.add(c)
    return sorted(cols)

f = gridenv.reset()
g = f.grids[-1]
print("bottom marker cols", markerpos(g))
print("top marker cols", topmarkerpos(g))

# click far away, e.g. x=40,y=59
f = gridenv.step("ACTION6", x=40, y=59)
g = f.grids[-1]
print("after click x=40,y=59:")
print("bottom marker cols", markerpos(g))
print("top marker cols", topmarkerpos(g))
print("state", f.state, "count", f.action_count)

f = gridenv.step("ACTION6", x=40, y=59)
g = f.grids[-1]
print("after click again x=40,y=59:")
print("bottom marker cols", markerpos(g))
print("state", f.state, "count", f.action_count)
