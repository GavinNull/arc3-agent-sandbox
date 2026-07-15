import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def find15(g):
    return sorted([(r,c) for r in range(64) for c in range(64) if g[r][c]==15])

f = gridenv.reset()
seq = [(9,59),(17,59),(25,59),(31,59),(31,50),(31,41),(31,32),(31,23),(31,14),(31,11),(36,13),(41,15),(46,15)]
for (x,y) in seq:
    f = gridenv.step("ACTION6", x=x, y=y)
g = f.grids[-1]
print("start", find15(g))

# try swapped coords, and try many various points broadly across whole board, safe rows only (avoid blob 23-31,29-37 +/-5 buffer and cols)
tests = [(1,9),(1,0),(9,0),(0,0),(15,0),(31,10),(31,63),(0,63),(63,0),(63,63)]
for (x,y) in tests:
    f = gridenv.step("ACTION6", x=x, y=y)
    if not f.grids:
        print((x,y),"GAME OVER"); break
    g = f.grids[-1]
    fifteens = find15(g)
    print((x,y), "->", fifteens, f.state, f.levels_completed)
