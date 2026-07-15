import gridenv, random

def markerpos(f):
    g = f.grids[-1]
    pts = [(r,c) for r,row in enumerate(g) for c,v in enumerate(row) if v==12]
    if not pts: return None
    rs=[p[0] for p in pts]; cs=[p[1] for p in pts]
    return (min(rs),min(cs))

f = gridenv.reset()
pos = markerpos(f)
actions = ['ACTION1','ACTION2','ACTION3','ACTION4']
random.seed(7)
for i in range(140):
    a = random.choice(actions)
    f = gridenv.step(a)
    newpos = markerpos(f)
    if i >= 125:
        print(i, a, 'pos', newpos, f.state)
    pos = newpos
    if f.state != 'NOT_FINISHED':
        print('STATE CHANGE at', i, f.state)
        break
