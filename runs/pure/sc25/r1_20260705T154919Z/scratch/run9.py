import gridenv

def diffcount(a,b):
    cells=[]
    for r in range(64):
        for c in range(64):
            if a[r][c]!=b[r][c]:
                cells.append((r,c,a[r][c],b[r][c]))
    return cells

f = gridenv.reset()
g0 = f.grids[-1]
print('reset ac', f.action_count)

clicks = [(30,50),(30,50),(25,55),(35,55),(30,60),(30,60)]
for (x,y) in clicks:
    f = gridenv.step("ACTION6", x=x, y=y)
    g1 = f.grids[-1]
    cells = diffcount(g0,g1)
    print('click',x,y,'ac',f.action_count,'ndiff',len(cells))
    for c in cells:
        print('   ',c)
    g0 = g1
