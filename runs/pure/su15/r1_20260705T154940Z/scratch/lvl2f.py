import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def diff(g1,g2):
    return [(r,c,g1[r][c],g2[r][c]) for r in range(64) for c in range(64) if g1[r][c]!=g2[r][c]]

f = gridenv.reset()
seq = [(9,59),(17,59),(25,59),(31,59),(31,50),(31,41),(31,32),(31,23),(31,14),(31,11),(36,13),(41,15),(46,15)]
for (x,y) in seq:
    f = gridenv.step("ACTION6", x=x, y=y)
g0 = f.grids[-1]

# click exactly on the 11-block pixel
f = gridenv.step("ACTION6", x=13, y=1)
g1 = f.grids[-1]
print("click 11-block (13,1):", diff(g0,g1), f.state)

f = gridenv.step("ACTION6", x=9, y=1)
g2 = f.grids[-1]
print("click 15-block (9,1):", diff(g1,g2), f.state)

f = gridenv.step("ACTION6", x=5, y=1)
g3 = f.grids[-1]
print("click 6-block (5,1):", diff(g2,g3), f.state)

f = gridenv.step("ACTION6", x=1, y=1)
g4 = f.grids[-1]
print("click 10-block (1,1):", diff(g3,g4), f.state)
