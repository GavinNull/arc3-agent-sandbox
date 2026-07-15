import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import wrapper
import numpy as np

L0 = ['ACTION1']*5 + ['ACTION4'] + ['ACTION1']*5 + ['ACTION4'] + ['ACTION1']*3 + ['ACTION4'] + ['ACTION1']*6 + ['ACTION4'] + ['ACTION1']*5

f = wrapper.do_reset()
for a in L0:
    f = wrapper.act(a)
print("entered level1:", f.state, f.levels_completed, f.action_count)

def g_of(f):
    return np.array(f.grids[-1])

def show_slot(g, slot_idx):
    cand_units=[(7,13),(14,20),(21,27),(28,34),(35,41),(42,48),(49,55)]
    c0,c1 = cand_units[slot_idx]
    return g[51:58, c0:c1+1]

# move cursor to slot 0 using ACTION3 once, check bracket position
f1 = wrapper.act('ACTION3')
g1 = g_of(f1)
print("bracket rows 48-49 nonzero cols:", np.where(g1[48]!=3)[0], np.where(g1[49]!=3)[0])

before = show_slot(g1, 6).copy()
print("slot6 before ACTION1 presses:")
print(before)

for i in range(8):
    f1 = wrapper.act('ACTION1')
    g1 = g_of(f1)
    cur = show_slot(g1,6)
    changed = not np.array_equal(cur, before)
    print(f"press{i+1}: changed_from_prev_capture={changed}")
    print(cur)
    before = cur
