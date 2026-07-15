import gridenv

def markerpos(f):
    g = f.grids[-1]
    pts = [(r,c) for r,row in enumerate(g) for c,v in enumerate(row) if v==12]
    if not pts: return None
    rs=[p[0] for p in pts]; cs=[p[1] for p in pts]
    return (min(rs),min(cs))

f = gridenv.reset()
print('start', markerpos(f), f.state)
seq = ['ACTION1']*6  # go up to row15,col34
for a in seq:
    f = gridenv.step(a)
    print(a, markerpos(f), f.state)
    if f.state != 'NOT_FINISHED':
        break
# now try to go further up into the box
for a in ['ACTION1']*3:
    f = gridenv.step(a)
    print(a, markerpos(f), f.state)
    if f.state != 'NOT_FINISHED':
        break
