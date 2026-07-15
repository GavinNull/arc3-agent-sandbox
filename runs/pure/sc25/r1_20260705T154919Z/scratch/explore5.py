import gridenv

def show(g, r0=0, r1=64, c0=0, c1=64):
    for r in range(r0, r1):
        print(r, ' '.join(f'{g[r][c]:2d}' for c in range(c0, c1)))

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

# click at various points in left grid, note x=col,y=row
clicks = [(16,51),(12,51),(18,54),(15,58)]
for (x,y) in clicks:
    f = gridenv.step("ACTION6", x=x, y=y)
    g1 = f.grids[-1]
    n, cells = diffcount(g0, g1)
    print('click', x, y, 'state', f.state, 'diffs', n)
    for c in cells[:15]:
        print('   ', c)
    g0 = g1
