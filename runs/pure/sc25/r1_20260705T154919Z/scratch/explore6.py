import gridenv

def diffcount(a,b):
    n=0
    cells=[]
    for r in range(64):
        for c in range(64):
            if a[r][c]!=b[r][c]:
                n+=1
                cells.append((r,c,a[r][c],b[r][c]))
    return n, cells

f = gridenv.reset()
g0 = f.grids[-1]

clicks = [(14,19), (40,20), (30,53), (25,49), (5,5), (60,60)]
for (x,y) in clicks:
    f = gridenv.step("ACTION6", x=x, y=y)
    g1 = f.grids[-1]
    n, cells = diffcount(g0, g1)
    print('click', x, y, 'state', f.state, 'diffs', n)
    for c in cells[:15]:
        print('   ', c)
    g0 = g1
