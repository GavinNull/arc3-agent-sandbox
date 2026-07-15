import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def show(g, lo=0, hi=64):
    for r,row in enumerate(g):
        print(r, " ".join(f"{v:2d}" if v!=0 else " ." for v in row[lo:hi]))

f = gridenv.reset()
g0 = f.grids[-1]
print("=== initial rows 0-20, cols 25-45 ===")
show(g0[0:20], 25,45)
print("=== initial rows 55-64, cols 0-15 ===")
for r in range(55,64):
    print(r, " ".join(f"{v:2d}" if v!=0 else " ." for v in g0[r][0:15]))
