import sys
from pathlib import Path
SCRATCH = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRATCH))
sys.path.insert(0, str(SCRATCH.parent))
import wrapper
from view import load, diff

def blockinfo(g):
    # find bounding boxes of value 10 cells, split into connected components (two blocks)
    cells = [(r,c) for r,row in enumerate(g) for c,v in enumerate(row) if v==10]
    if not cells:
        return []
    cells.sort()
    # simple clustering by column gap
    xs = sorted(set(c for r,c in cells))
    groups = []
    cur = [xs[0]]
    for x in xs[1:]:
        if x - cur[-1] <= 1:
            cur.append(x)
        else:
            groups.append(cur); cur=[x]
    groups.append(cur)
    out = []
    for grp in groups:
        gc = set(grp)
        pts = [(r,c) for r,c in cells if c in gc]
        rs = [p[0] for p in pts]; cs=[p[1] for p in pts]
        out.append((min(rs),max(rs),min(cs),max(cs)))
    return out

f0 = wrapper.do_reset()
g0 = f0.grids[-1]
print("reset blocks:", blockinfo(g0))
print("meta", f0.state, f0.levels_completed, f0.action_count, f0.available_actions)

for act_name in ["ACTION1","ACTION2","ACTION3","ACTION4","ACTION6"]:
    wrapper.do_reset()
    for i in range(4):
        if act_name == "ACTION6":
            f = wrapper.act(act_name, x=32, y=32)
        else:
            f = wrapper.act(act_name)
        g = f.grids[-1]
        print(act_name, "step", i+1, "blocks:", blockinfo(g), "state:", f.state, "count:", f.action_count)
