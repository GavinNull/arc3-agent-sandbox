import gridenv

def show(g, r0=0, r1=64, c0=0, c1=64):
    for r in range(r0, r1):
        print(r, ' '.join(f'{g[r][c]:2d}' for c in range(c0, c1)))

f = gridenv.reset()
centers = [(25,50),(30,50),(35,50),(25,55),(30,55),(35,55),(25,60),(30,60),(35,60)]
seq = [centers[0]] + centers
for (x,y) in seq:
    f = gridenv.step("ACTION6", x=x, y=y)

print('state', f.state, 'avail', f.available_actions, 'ac', f.action_count)
g = f.grids[-1]
print('left grid (puzzle)')
show(g, 49, 60, 11, 22)
print('full bar column 62-63')
for r in range(64):
    print(r, g[r][62], g[r][63])
