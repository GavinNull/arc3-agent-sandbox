import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def show(g):
    for row in g:
        print("".join(str(v) if v!=0 else "." for v in row))

f = gridenv.reset()
g0 = f.grids[-1]
f = gridenv.step("ACTION6", x=5, y=59)
g1 = f.grids[-1]
show(g1)
print("action_count", f.action_count, "avail", f.available_actions)
