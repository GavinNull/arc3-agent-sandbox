import gridenv

def show(f):
    g = f.grids[-1]
    pts = [(r,c) for r,row in enumerate(g) for c,v in enumerate(row) if v==12]
    if pts:
        rs=[p[0] for p in pts]; cs=[p[1] for p in pts]
        print('marker bbox', min(rs),min(cs),max(rs),max(cs))
    print('state', f.state, f.levels_completed, f.win_levels)

f = gridenv.reset()
show(f)
for a in ['ACTION2']:
    f = gridenv.step(a)
    show(f)
