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
    if f.state != 'NOT_FINISHED':
        raise SystemExit('STATE '+f.state)

for a in ['ACTION1']*4 + ['ACTION3']*4 + ['ACTION2']*2:
    mv(a)
print('pos', markerpos(f), f.state)
g = f.grids[-1]
for r in range(25,40):
    print(r, ''.join(str(v) for v in g[r][5:35]))
