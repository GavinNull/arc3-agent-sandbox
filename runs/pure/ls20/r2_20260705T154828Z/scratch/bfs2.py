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

f = gridenv.reset()
seq = ["ACTION1"]*4 + ["ACTION3"]*3 + ["ACTION2"]*1
seq += ["ACTION4"]*3 + ["ACTION1"]*3
seq += ["ACTION4"]*2 + ["ACTION1"]*3
for act in seq:
    f = gridenv.step(act)
grid = f.grids[-1]
sp = special(grid)
r0,r1,col0,col1 = bbox(sp[12])
H = r1-r0+1; W = col1-col0+1
print("block size", H, W, "start", r0, col0)
print("all 9 pts:", sp[9])

def walkable(v): return v not in (4,5)
STEP=5
def can_place(r,c):
    if r<0 or c<0 or r+H>64 or c+W>64: return False
    for rr in range(r,r+H):
        for cc in range(c,c+W):
            if not walkable(grid[rr][cc]):
                return False
    return True

start=(r0,col0)
visited={start}
q=deque([start])
parent={}
while q:
    cur=q.popleft()
    r,c=cur
    for name,(dr,dc) in [("A1",(-STEP,0)),("A2",(STEP,0)),("A3",(0,-STEP)),("A4",(0,STEP))]:
        nr,nc=r+dr,c+dc
        if (nr,nc) not in visited and can_place(nr,nc):
            visited.add((nr,nc))
            parent[(nr,nc)]=(cur,name)
            q.append((nr,nc))

print("reachable count", len(visited))
goalset = set(sp[9])
best=None
for pos in visited:
    r,c = pos
    footprint = set((rr,cc) for rr in range(r,r+H) for cc in range(c,c+W))
    hits = footprint & goalset
    if hits:
        print("pos",pos,"overlaps goal cells",hits)
        best = pos
if best:
    path=[]
    cur=best
    while cur in parent:
        cur,name = parent[cur]
        path.append(name)
    path.reverse()
    print("path", path)
