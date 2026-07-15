import gridenv
f = gridenv.reset()
grid = f.grids[-1]
for r,row in enumerate(grid):
    for c,v in enumerate(row):
        if v in (0,1,2):
            print(v, r, c)
