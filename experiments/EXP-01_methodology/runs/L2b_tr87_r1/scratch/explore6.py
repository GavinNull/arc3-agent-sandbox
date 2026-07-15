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

def g_of(f): return np.array(f.grids[-1])

g0 = g_of(f)
target_before = g0[40:47, 15:48].copy()
print("target band before:")
print(target_before)

cand_units=[(7,13),(14,20),(21,27),(28,34),(35,41),(42,48),(49,55)]
cand3_shape = g0[51:58, cand_units[3][0]:cand_units[3][1]+1].copy()

# dial slot0 (already selected, no ACTION3 needed) via ACTION1 x4
for i in range(4):
    f = wrapper.act('ACTION1')
g = g_of(f)
slot0_now = g[51:58, cand_units[0][0]:cand_units[0][1]+1]
print("slot0 after 4x ACTION1:")
print(slot0_now)

def transforms(a):
    return {'id':a,'fliplr':np.fliplr(a),'flipud':np.flipud(a),'rot180':np.rot90(a,2),
            'rot90':np.rot90(a,1),'rot270':np.rot90(a,3),'transpose':a.T,
            'antitranspose':np.fliplr(np.flipud(a.T))}
def eq(a,b): return a.shape==b.shape and np.array_equal(a,b)
found=[tn for tn,tv in transforms(cand3_shape).items() if eq(tv, slot0_now)]
print("slot0_now matches cand3 shape via:", found)

# now confirm with ACTION4
f = wrapper.act('ACTION4')
g_after = g_of(f)
print("state after ACTION4:", f.state, f.levels_completed, f.action_count)
target_after = g_after[40:47, 15:48]
print("target band after ACTION4:")
print(target_after)
print("target changed:", not np.array_equal(target_before, target_after))
