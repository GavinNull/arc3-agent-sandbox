import gridenv

def zeros(f):
    g = f.grids[-1]
    return [(r,c) for r,row in enumerate(g) for c,v in enumerate(row) if v==0]

f = gridenv.reset()
print('RESET', zeros(f))
for a in ['ACTION1','ACTION2','ACTION3','ACTION4']:
    f = gridenv.step(a)
    print(a, f.state, zeros(f))
