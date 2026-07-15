import gridenv

def marker(f):
    g = f.grids[-1]
    pts = [(r,c) for r,row in enumerate(g) for c,v in enumerate(row) if v==12]
    if not pts: return None
    rs = [p[0] for p in pts]; cs=[p[1] for p in pts]
    return (min(rs),min(cs),max(rs),max(cs))

f = gridenv.reset()
print('start', marker(f), f.state)
seq = ['ACTION1']*6 + ['ACTION2']*6 + ['ACTION3']*10 + ['ACTION4']*10
for a in seq:
    f = gridenv.step(a)
    print(a, marker(f), f.state, f.available_actions)
