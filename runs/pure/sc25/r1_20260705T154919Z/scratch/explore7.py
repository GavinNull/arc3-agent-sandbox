import gridenv

def show(g, r0=0, r1=64, c0=0, c1=64):
    for r in range(r0, r1):
        print(r, ' '.join(f'{g[r][c]:2d}' for c in range(c0, c1)))

def diffcount(a,b):
    n=0; cells=[]
    for r in range(64):
        for c in range(64):
            if a[r][c]!=b[r][c]:
                n+=1
                cells.append((r,c,a[r][c],b[r][c]))
    return n, cells

f = gridenv.reset()
g0 = f.grids[-1]
print('initial right grid')
show(g0, 47, 63, 22, 39)

f = gridenv.step("ACTION6", x=25, y=49)
g1 = f.grids[-1]
print('after click(25,49)')
show(g1, 47, 63, 22, 39)
n,cells = diffcount(g0,g1)
print('diffs', n)
g0=g1

f = gridenv.step("ACTION6", x=25, y=49)
g1 = f.grids[-1]
print('after click(25,49) again')
show(g1, 47, 63, 22, 39)
n,cells = diffcount(g0,g1)
print('diffs', n, cells[:15])
