import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import wrapper
import numpy as np

L0 = ['ACTION1']*5 + ['ACTION4'] + ['ACTION1']*5 + ['ACTION4'] + ['ACTION1']*3 + ['ACTION4'] + ['ACTION1']*6 + ['ACTION4'] + ['ACTION1']*5

f = wrapper.do_reset()
for a in L0:
    f = wrapper.act(a)

print("after L0:", f.state, f.levels_completed, f.action_count, f.available_actions)
g = np.array(f.grids[-1])
np.save(str(Path(__file__).resolve().parent / "level1_entry_grid.npy"), g)

def find_runs(row, val):
    runs = []
    in_run = False
    start = None
    for i, v in enumerate(row):
        if v == val and not in_run:
            in_run = True
            start = i
        if v != val and in_run:
            in_run = False
            runs.append((start, i-1))
    if in_run:
        runs.append((start, len(row)-1))
    return runs

# find rows containing color 7 (orange) and 11 (cyan) and 3(green bg) etc
colors_per_row = [set(g[r].tolist()) for r in range(64)]
for r in range(64):
    print(r, sorted(colors_per_row[r]))
