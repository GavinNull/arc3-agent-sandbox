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
print('reset', f.state, f.action_count)

pts = [(13,51),(13,51),(19,51),(13,57)]
for (x,y) in pts:
    f = gridenv.step("ACTION6", x=x, y=y)
    g1 = f.grids[-1]
    n,cells = diffcount(g0,g1)
    print('click',x,y,'state',f.state,'ac',f.action_count,'diffs',n)
    for c in cells[:12]:
        print('  ',c)
    g0=g1
