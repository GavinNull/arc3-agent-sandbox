import gridenv

def markerpos(f):
    g = f.grids[-1]
    pts = [(r,c) for r,row in enumerate(g) for c,v in enumerate(row) if v==12]
    if not pts: return None
    rs=[p[0] for p in pts]; cs=[p[1] for p in pts]
    return (min(rs),min(cs))

f = gridenv.reset()
seq = ['ACTION1']*6
for a in seq:
    f = gridenv.step(a)
print('at', markerpos(f), f.state)
for a in ['ACTION3','ACTION1','ACTION4','ACTION1','ACTION2','ACTION1']:
    f = gridenv.step(a)
    print(a, markerpos(f), f.state)
    if f.state != 'NOT_FINISHED':
        break
