import sys
from pathlib import Path
SCRATCH = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRATCH))
sys.path.insert(0, str(SCRATCH.parent))
import wrapper
import model2 as M

path = ['ACTION1', 'ACTION1', 'ACTION3', 'ACTION1', 'ACTION3', 'ACTION1', 'ACTION1', 'ACTION1',
        'ACTION1', 'ACTION1', 'ACTION4', 'ACTION1', 'ACTION4', 'ACTION4']

f = wrapper.do_reset()
for i, a in enumerate(path):
    f = wrapper.act(a)
    g = f.grids[-1]
    boxes = M.find_blocks(g)
    print(i, a, "boxes:", boxes, "merged:", M.merged(boxes), "state:", f.state, "lvl:", f.levels_completed)
