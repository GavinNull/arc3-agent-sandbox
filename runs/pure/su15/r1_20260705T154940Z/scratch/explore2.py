import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

def show(g):
    for row in g:
        print("".join(str(v) if v!=0 else "." for v in row))

# click on the creature blob center (row~15, col~50)
f = gridenv.step("ACTION6", x=50, y=15)
print("STATE", f.state, f.available_actions, f.action_count)
show(f.grids[-1])
