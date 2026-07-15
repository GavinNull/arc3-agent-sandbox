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

f = gridenv.reset()
xs = [13,14,15,16,17,18,19,20,21,22,25,30,35,40,45,50,55,60,63]
for x in xs:
    f = gridenv.step("ACTION6", x=x, y=59)
    if not f.grids:
        print(x, "GAME OVER"); break
    g = f.grids[-1]
    print("x=",x,"-> marker", botmarker(g), f.state)
    if f.state != "NOT_FINISHED":
        break
