import gridenv

def diffcount(a,b):
    n=0
    cells=[]
    for r in range(64):
        for c in range(64):
            if a[r][c]!=b[r][c]:
                n+=1
                if len(cells)<20:
                    cells.append((r,c,a[r][c],b[r][c]))
    return n, cells

f = gridenv.reset()
g0 = f.grids[-1]
print('avail', f.available_actions)

for act in [1,2,3,4]:
    f = gridenv.step(f"ACTION{act}")
    g1 = f.grids[-1]
    n, cells = diffcount(g0, g1)
    print(act, 'state', f.state, 'diffs', n, cells[:10])
    g0 = g1
