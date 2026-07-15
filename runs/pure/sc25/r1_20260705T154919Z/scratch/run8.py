import gridenv

f = gridenv.reset()
x,y = (30,50)  # a '0' cell
for i in range(6):
    f = gridenv.step("ACTION6", x=x, y=y)
    g = f.grids[-1]
    print(i, 'val', g[49][29], 'state', f.state, 'ac', f.action_count)
