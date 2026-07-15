import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import wrapper
import viz

STATES = wrapper.STATES


def load(h):
    return json.loads((STATES / f"{h}.json").read_text())


f = wrapper.do_reset()
h0 = wrapper._hash_grid(f.grids[-1])
print("reset hash", h0)

for act_name in ["ACTION1", "ACTION2", "ACTION3", "ACTION4", "ACTION5"]:
    f2 = wrapper.act(act_name)
    h1 = wrapper._hash_grid(f2.grids[-1])
    g0 = load(h0)
    g1 = load(h1)
    print(act_name, "->", viz.diff_summary(g0, g1))
    d = viz.diff(g0, g1)
    if d:
        print("  sample cells:", d[:8])
    # reset back to compare each action from same base state
    f = wrapper.do_reset()
    h0 = wrapper._hash_grid(f.grids[-1])
