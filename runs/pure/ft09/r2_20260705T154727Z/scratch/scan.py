import gridenv

f = gridenv.reset()
prev = f.grids[-1]
changed = []
for y in range(0,64,4):
    for x in range(0,64,4):
        f = gridenv.step('ACTION6', x=x, y=y)
        cur = f.grids[-1]
        if cur != prev:
            changed.append((x,y,len(f.grids)))
            print("CHANGED", x, y, len(f.grids), f.action_count, f.state)
        prev = cur
        if f.state != 'NOT_FINISHED':
            print("STATE CHANGE", f.state, x, y)
print("total changed", len(changed))
print("total actions", f.action_count)
