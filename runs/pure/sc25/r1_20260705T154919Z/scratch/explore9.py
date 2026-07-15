import gridenv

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

# 9 cell centers of right grid macro cells
centers = []
rows = [50,55,60]
cols = [25,30,35]
for r in rows:
    for c in cols:
        centers.append((c,r))

for (x,y) in centers:
    f = gridenv.step("ACTION6", x=x, y=y)
    g1 = f.grids[-1]
    n, cells = diffcount(g0, g1)
    print('click', x, y, 'diffs', n, cells[:9])
    g0 = g1
