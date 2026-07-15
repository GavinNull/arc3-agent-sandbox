import sys
from pathlib import Path
SCRATCH = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRATCH))
sys.path.insert(0, str(SCRATCH.parent))
import wrapper
import model2 as M

base = ['ACTION1', 'ACTION1', 'ACTION3', 'ACTION1', 'ACTION3', 'ACTION1', 'ACTION1', 'ACTION1',
        'ACTION1', 'ACTION1', 'ACTION4', 'ACTION1', 'ACTION4', 'ACTION4']

for extra in ["ACTION1", "ACTION2", "ACTION3", "ACTION4"]:
    f = wrapper.do_reset()
    for a in base:
        f = wrapper.act(a)
    f = wrapper.act(extra)
    print("extra", extra, "-> state:", f.state, "lvl:", f.levels_completed, "count:", f.action_count)
