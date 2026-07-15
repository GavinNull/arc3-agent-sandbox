import gridenv

def show(g, r0=0, r1=64, c0=0, c1=64):
    for r in range(r0, r1):
        print(r, ' '.join(f'{g[r][c]:2d}' for c in range(c0, c1)))

f = gridenv.reset()
print('reset', f.state, f.action_count)

zero_centers = [(30,50),(25,55),(35,55),(30,60)]
seq = [zero_centers[0]] + zero_centers
for (x,y) in seq:
    f = gridenv.step("ACTION6", x=x, y=y)
    print('click',x,y,'state',f.state,'ac',f.action_count,'lc',f.levels_completed)
    if f.state != 'NOT_FINISHED':
        break

g = f.grids[-1]
show(g, 47,63,22,39)
