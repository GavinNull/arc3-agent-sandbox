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
pts = [(15,51),(15,51),(12,54),(18,54),(15,57)]
for (x,y) in pts:
    f = gridenv.step("ACTION6", x=x, y=y)
    g1 = f.grids[-1]
    d = diffcount(g0,g1)
    print('click',x,y,'ac',f.action_count,'state',f.state,'ndiff',len(d))
    g0=g1
