import gridenv

def diff(g1, g2):
    d = []
    for r in range(len(g1)):
        for c in range(len(g1[r])):
            if g1[r][c] != g2[r][c]:
                d.append((r,c,g1[r][c],g2[r][c]))
    return d

f = gridenv.reset()
prev = f.grids[-1]
for a in ['ACTION1','ACTION2','ACTION3','ACTION4','ACTION1','ACTION1','ACTION1','ACTION1','ACTION1']:
    f = gridenv.step(a)
    cur = f.grids[-1]
    d = diff(prev, cur)
    print(a, f.state, 'ndiff', len(d), d[:10])
    prev = cur
