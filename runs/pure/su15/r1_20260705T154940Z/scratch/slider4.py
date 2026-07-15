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

def show_full(g):
    for r,row in enumerate(g):
        s = " ".join(f"{v:2d}" if v!=0 else " ." for v in row)
        print(r, s)

f = gridenv.reset()
g = f.grids[-1]
print("start", botmarker(g))

for x in [13,14,15,16,17,18,20]:
    f = gridenv.step("ACTION6", x=x, y=59)
    g = f.grids[-1]
    print("x=",x,"-> marker", botmarker(g), f.state)

print("=== full grid at max reached ===")
show_full(g)
