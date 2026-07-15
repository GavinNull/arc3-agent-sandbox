import gridenv
f = gridenv.reset()
grid = f.grids[-1]
print("before", grid[40][34], grid[42][34])
f = gridenv.step("ACTION1")
grid = f.grids[-1]
print("after1", grid[40][34], grid[42][34])
f = gridenv.step("ACTION1")
grid = f.grids[-1]
print("after2", grid[40][34], grid[42][34])
