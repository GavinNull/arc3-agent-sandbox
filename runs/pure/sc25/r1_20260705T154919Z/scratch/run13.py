import gridenv

f = gridenv.reset()
for i in range(8):
    f = gridenv.step("ACTION3")
print('after 8x ACTION3 ac',f.action_count,'state',f.state)
g = f.grids[-1]
def show(g, r0,r1,c0,c1):
    for row in range(r0,r1):
        print(row, ' '.join(f'{g[row][c]:2d}' for c in range(c0,c1)))
show(g,17,23,10,20)
