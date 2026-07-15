import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

f = gridenv.reset()
seq = [(9,59),(17,59),(25,59),(31,59),(31,50),(31,41),(31,32),(31,23),(31,14),(31,11),(36,13),(41,15),(46,15)]
for (x,y) in seq:
    f = gridenv.step("ACTION6", x=x, y=y)
print("level after seq1", f.levels_completed)

f = gridenv.step("ACTION6", x=33, y=27)
print("click blob directly ->", f.state, f.levels_completed, f.action_count)
