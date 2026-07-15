import sys
sys.path.insert(0,".")
sys.path.insert(0,"scratch")
import gridenv
from lib import bbox_show, show

f = gridenv.reset()
print("init", f.state, f.available_actions, f.action_count)
bbox_show(f.grids[-1], "initial")
