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
for (act,x,y) in [("ACTION7",35,5),("ACTION7",31,5),("ACTION6",31,4),("ACTION6",31,6),("ACTION6",31,3),("ACTION6",31,7)]:
    f = gridenv.step(act, x=x, y=y)
    if not f.grids:
        print(act,x,y,"GAME OVER"); break
    g = f.grids[-1]
    print(act,x,y,"-> top", topmarker(g), f.state)
