import sys
from pathlib import Path
SCRATCH = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRATCH))
sys.path.insert(0, str(SCRATCH.parent))
import wrapper
import model2 as M
from view import render

path = ['ACTION1', 'ACTION1', 'ACTION3', 'ACTION1', 'ACTION3', 'ACTION1', 'ACTION1', 'ACTION1',
        'ACTION1', 'ACTION1', 'ACTION4', 'ACTION1', 'ACTION4', 'ACTION4']

f = wrapper.do_reset()
for a in path:
    f = wrapper.act(a)
g = f.grids[-1]
print("state", f.state, "levels_completed", f.levels_completed, "count", f.action_count)
print(render(g, (5, 20, 20, 48)))
