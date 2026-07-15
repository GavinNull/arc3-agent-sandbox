import gridenv

f = gridenv.reset()
seq = ["ACTION1"]*4 + ["ACTION3"]*3 + ["ACTION2"]*1
seq += ["ACTION4"]*3 + ["ACTION1"]*3
seq += ["ACTION4"]*2 + ["ACTION1"]*3
for act in seq:
    f = gridenv.step(act)
grid = f.grids[-1]
def walkable(v): return v not in (4,5)
for r in range(38,47):
    open_cols = [c for c in range(64) if walkable(grid[r][c])]
    print(r, open_cols)
