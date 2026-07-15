import gridenv

def show(g, r0=0, r1=64, c0=0, c1=64):
    for r in range(r0, r1):
        print(r, ' '.join(f'{g[r][c]:2d}' for c in range(c0, c1)))

f = gridenv.reset()
print('reset state', f.state, f.available_actions)

centers = [(25,50),(30,50),(35,50),(25,55),(30,55),(35,55),(25,60),(30,60),(35,60)]
# click first one twice due to observed first-click-ignored quirk
seq = [centers[0]] + centers
for i,(x,y) in enumerate(seq):
    f = gridenv.step("ACTION6", x=x, y=y)
    print(i, 'click', x, y, 'state', f.state, 'lc', f.levels_completed, 'ac', f.action_count)
    if f.state != 'NOT_FINISHED':
        break

g = f.grids[-1]
print('final right grid:')
show(g, 47, 63, 22, 39)
print('bar:')
show(g, 0, 10, 62, 64)
