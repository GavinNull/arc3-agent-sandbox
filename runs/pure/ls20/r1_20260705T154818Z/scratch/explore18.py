import gridenv

def markerpos(f):
    g = f.grids[-1]
    pts = [(r,c) for r,row in enumerate(g) for c,v in enumerate(row) if v==12]
    if not pts: return None
    rs=[p[0] for p in pts]; cs=[p[1] for p in pts]
    return (min(rs),min(cs))

f = gridenv.reset()
def mv(a):
    global f
    f = gridenv.step(a)
    print(a, markerpos(f), f.state, f.levels_completed, f.available_actions)
    if f.state != 'NOT_FINISHED':
        raise SystemExit('STATE '+f.state)

print('start avail', f.available_actions)
# approach box directly below start
mv('ACTION2')
mv('ACTION2')
