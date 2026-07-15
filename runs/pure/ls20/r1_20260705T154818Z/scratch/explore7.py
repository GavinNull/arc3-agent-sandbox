import gridenv, itertools, random

def markerpos(f):
    g = f.grids[-1]
    pts = [(r,c) for r,row in enumerate(g) for c,v in enumerate(row) if v==12]
    if not pts: return None
    rs=[p[0] for p in pts]; cs=[p[1] for p in pts]
    return (min(rs),min(cs))

f = gridenv.reset()
pos = markerpos(f)
visited = {pos}
print('start', pos)
actions = ['ACTION1','ACTION2','ACTION3','ACTION4']
random.seed(1)
for i in range(120):
    a = random.choice(actions)
    f = gridenv.step(a)
    newpos = markerpos(f)
    if newpos != pos:
        pos = newpos
        if pos not in visited:
            visited.add(pos)
            print(i, a, pos, 'NEW', f.state, f.levels_completed)
    if f.state != 'NOT_FINISHED':
        print('STATE CHANGE', f.state)
        break
print('total visited', len(visited), visited)
print('final state', f.state, f.levels_completed, f.win_levels)
