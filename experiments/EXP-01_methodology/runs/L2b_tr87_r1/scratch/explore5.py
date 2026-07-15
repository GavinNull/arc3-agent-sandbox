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

def g_of(f):
    return np.array(f.grids[-1])

g0 = g_of(f)  # initial level1 state
cand_units=[(7,13),(14,20),(21,27),(28,34),(35,41),(42,48),(49,55)]
cand0_6 = [g0[51:58, c0:c1+1] for c0,c1 in cand_units]

# move to slot6 and cycle through 7 states
f = wrapper.act('ACTION3')
slot6_cycle = []
g = g_of(f)
slot6_cycle.append(g[51:58, 49:56])
for i in range(6):
    f = wrapper.act('ACTION1')
    g = g_of(f)
    slot6_cycle.append(g[51:58, 49:56])

def eq(a,b): return a.shape==b.shape and np.array_equal(a,b)

print("universal cycle (from slot6) vs cand0..6 identity:")
for i,c in enumerate(slot6_cycle):
    matches = [j for j,cb in enumerate(cand0_6) if eq(cb,c)]
    print(f"cyclepos{i}", "matches cand idx", matches)
