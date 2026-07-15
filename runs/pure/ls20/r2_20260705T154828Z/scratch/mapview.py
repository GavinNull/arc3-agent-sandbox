import gridenv
f = gridenv.reset()
grid = f.grids[-1]
palette = "0123456789ABCDEF"
for r in range(0,55):
    print(f"{r:2d}", "".join(palette[v] for v in grid[r][10:45]))
