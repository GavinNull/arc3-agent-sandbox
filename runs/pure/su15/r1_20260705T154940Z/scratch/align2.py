import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def show_full(g):
    for r,row in enumerate(g):
        s = " ".join(f"{v:2d}" if v!=0 else " ." for v in row)
        print(r, s)

f = gridenv.reset()
for x in [9,17,25,31]:
    f = gridenv.step("ACTION6", x=x, y=59)
g = f.grids[-1]
show_full(g)
print("avail", f.available_actions, "state", f.state)
