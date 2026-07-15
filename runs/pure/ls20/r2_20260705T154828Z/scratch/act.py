import gridenv, sys

def show(f):
    grid = f.grids[-1]
    print(f.state, f.levels_completed, f.action_count, f.available_actions)
    for r,row in enumerate(grid):
        for c,v in enumerate(row):
            if v in (0,1,2):
                print(v, r, c)

f = gridenv.reset()
for action in sys.argv[1:]:
    if "," in action:
        a, x, y = action.split(",")
        f = gridenv.step(a, x=int(x), y=int(y))
    else:
        f = gridenv.step(action)
show(f)
