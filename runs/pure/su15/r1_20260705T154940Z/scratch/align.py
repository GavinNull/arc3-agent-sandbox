import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def botmarker(g):
    cols=set()
    for r in range(58,61):
        for c in range(64):
            if g[r][c]==15:
                cols.add(c)
    return sorted(cols)
def topmarker(g):
    cols=set()
    for r in range(4,7):
        for c in range(64):
            if g[r][c]==15:
                cols.add(c)
    return sorted(cols)

f = gridenv.reset()
for x in [9,17,25,31]:
    f = gridenv.step("ACTION6", x=x, y=59)
    g = f.grids[-1]
    print("x=",x,"-> bot", botmarker(g), "top", topmarker(g), f.state, f.levels_completed)
