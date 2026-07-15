import gridenv
f = gridenv.reset()
for i in range(6):
    f = gridenv.step("ACTION1")
    grid = f.grids[-1]
    print(i, grid[40][34], grid[42][34], f.state, f.levels_completed)
