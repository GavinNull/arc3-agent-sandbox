import gridenv
f = gridenv.reset()
grid = f.grids[-1]
for r in range(25,41):
    open_cols = [c for c in range(64) if grid[r][c]==3]
    print(r, open_cols)
