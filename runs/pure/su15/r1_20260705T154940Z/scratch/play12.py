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

for x in [20,25,28,30,32,35,38,40,45,50,55,60,63]:
    f = gridenv.step("ACTION6", x=x, y=5)
    g = f.grids[-1]
    print("x=",x,"-> top", topmarker(g), f.state, f.action_count)
