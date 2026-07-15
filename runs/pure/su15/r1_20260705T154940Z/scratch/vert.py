import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def find15(g):
    return sorted([(r,c) for r in range(64) for c in range(64) if g[r][c]==15])

f = gridenv.reset()
for x in [9,17,25,31]:
    f = gridenv.step("ACTION6", x=x, y=59)
g = f.grids[-1]
print("before vert", find15(g))

f = gridenv.step("ACTION6", x=31, y=50)
g = f.grids[-1]
print("after click (31,50)", find15(g), f.state)

f = gridenv.step("ACTION6", x=31, y=40)
g = f.grids[-1]
print("after click (31,40)", find15(g), f.state)
