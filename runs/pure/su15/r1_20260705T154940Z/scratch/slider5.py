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

for x in [9,10,11,12,13,14,15,16,20,25,30]:
    f = gridenv.reset()
    f = gridenv.step("ACTION6", x=x, y=59)
    g = f.grids[-1]
    print("x=",x,"-> marker", botmarker(g))
