import gridenv

def show(g, r0=0, r1=64, c0=0, c1=64):
    for r in range(r0, r1):
        print(r, ' '.join(f'{g[r][c]:2d}' for c in range(c0, c1)))

f = gridenv.reset()
print('reset', f.state, f.action_count)
g = f.grids[-1]
print('right grid before')
show(g, 49,51,24,27)

for i in range(6):
    f = gridenv.step("ACTION3")
g = f.grids[-1]
print('after 6x ACTION3, ac', f.action_count)
show(g, 49,51,24,27)
print('left grid after')
show(g, 51,52,13,20)
