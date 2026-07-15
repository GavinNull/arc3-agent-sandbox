import gridenv
from collections import deque

def special(grid):
    cells = {}
    for r in range(64):
        for c in range(64):
            v = grid[r][c]
            if v not in (3,4,5):
                cells.setdefault(v, []).append((r,c))
    return cells

def bbox(pts):
    rs=[p[0] for p in pts]; cs=[p[1] for p in pts]
    return (min(rs),max(rs),min(cs),max(cs))

def components(pts):
    ptset = set(pts)
    seen = set()
    comps = []
    RADIUS = 2
    for p in pts:
        if p in seen: continue
        q=deque([p]); seen.add(p); comp=[p]
        while q:
            r,c = q.popleft()
            for dr in range(-RADIUS,RADIUS+1):
                for dc in range(-RADIUS,RADIUS+1):
                    if dr==0 and dc==0: continue
                    np=(r+dr,c+dc)
                    if np in ptset and np not in seen:
                        seen.add(np); comp.append(np); q.append(np)
        comps.append(comp)
    return comps

f = gridenv.reset()
grid = f.grids[-1]
sp = special(grid)
bb = bbox(sp[12])
print("bb", bb)
comps = components(sp[9])
for comp in comps:
    print(len(comp), bbox(comp))
