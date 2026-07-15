import gridenv

f = gridenv.reset()
grid = f.grids[-1]
pts = [(i,j) for i in range(64) for j in range(64) if grid[i][j]==14]
print(len(pts))
print(pts)
