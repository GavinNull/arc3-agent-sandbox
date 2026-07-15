import gridenv

f = gridenv.reset()
print('reset', f.state, f.action_count)

# click same "2" cell repeatedly (first click ignored quirk -> click twice first time)
x,y = (25,50)  # a '2' cell
for i in range(6):
    f = gridenv.step("ACTION6", x=x, y=y)
    g = f.grids[-1]
    print(i, 'val', g[49][24], 'state', f.state, 'ac', f.action_count)
