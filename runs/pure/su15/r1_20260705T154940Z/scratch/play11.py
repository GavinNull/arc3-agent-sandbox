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

def botmarker(g):
    cols=set()
    for r in range(58,61):
        for c in range(64):
            if g[r][c]==15:
                cols.add(c)
    return sorted(cols)

f = gridenv.reset()
g = f.grids[-1]
print("start top", topmarker(g), "bot", botmarker(g))

f = gridenv.step("ACTION6", x=40, y=5)
g = f.grids[-1]
print("ACTION6 x=40,y=5 -> top", topmarker(g), "bot", botmarker(g), f.state)

f = gridenv.step("ACTION7", x=50, y=5)
g = f.grids[-1]
print("ACTION7 x=50,y=5 -> top", topmarker(g), "bot", botmarker(g), f.state)

f = gridenv.step("ACTION7", x=10, y=59)
g = f.grids[-1]
print("ACTION7 x=10,y=59 -> top", topmarker(g), "bot", botmarker(g), f.state)
