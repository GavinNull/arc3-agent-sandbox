import numpy as np
from pathlib import Path

g = np.load(str(Path(__file__).resolve().parent / "level1_entry_grid.npy"))

def col_runs(row_slice_2d, val):
    # find columns where val appears in any row of the slice
    mask = (row_slice_2d == val).any(axis=0)
    runs = []
    in_run = False
    start = None
    for i, m in enumerate(mask):
        if m and not in_run:
            in_run = True; start = i
        if not m and in_run:
            in_run = False; runs.append((start, i-1))
    if in_run:
        runs.append((start, len(mask)-1))
    return runs

# Legend triples: rows (4-10),(13-19),(22-28)
for rlabel, (r0,r1) in [("legend1",(4,11)),("legend2",(13,20)),("legend3",(22,29))]:
    sub = g[r0:r1]
    orange_runs = col_runs(sub, 7)
    cyan_runs = col_runs(sub, 11)
    print(rlabel, "orange cols", orange_runs, "cyan cols", cyan_runs)

# target rows 40-46
sub = g[40:47]
print("target orange cols", col_runs(sub,7))

# candidates rows 51-57
sub = g[51:58]
print("candidate cyan cols", col_runs(sub,11))
