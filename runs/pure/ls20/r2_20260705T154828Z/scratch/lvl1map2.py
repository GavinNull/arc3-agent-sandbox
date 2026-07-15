import gridenv

f = gridenv.reset()
seq = ["ACTION1"]*4 + ["ACTION3"]*3 + ["ACTION2"]*1
seq += ["ACTION4"]*3 + ["ACTION1"]*3
seq += ["ACTION4"]*2 + ["ACTION1"]*3
for act in seq:
    f = gridenv.step(act)
grid = f.grids[-1]
for r in range(15,40):
    open_cols = [c for c in range(64) if grid[r][c]==3]
    print(r, open_cols)
