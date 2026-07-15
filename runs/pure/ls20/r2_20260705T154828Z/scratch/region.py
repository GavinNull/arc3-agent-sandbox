import gridenv
f = gridenv.reset()
grid = f.grids[-1]
palette = "0123456789ABCDEF"
for r in range(38,50):
    print(r, "".join(palette[c] for c in grid[r][20:45]))
