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
c = special(grid)
r0,r1,c0,c1 = bbox(c[12])
H = r1-r0+1; W = c1-c0+1
print("block size", H, W, "start", r0,c0)

goal_pts = [p for p in c[9] if not (p[0] in range(r0+2,r0+5) and p[1] in range(c0,c0+5))]
# separate goal clusters roughly - just try all 9 pts not part of the decorative rectangle under spawn
print("candidate goal pts", c[9])

def walkable(v): return v not in (4,5)
STEP=5
def can_place(r,c):
    if r<0 or c<0 or r+H>64 or c+W>64: return False
    for rr in range(r,r+H):
        for cc in range(c,c+W):
            if not walkable(grid[rr][cc]):
                return False
    return True

start=(r0,c0)
visited={start}
q=deque([start])
parent={}
while q:
    cur=q.popleft()
    r,c=cur
    for name,(dr,dc) in [("U",(-STEP,0)),("D",(STEP,0)),("L",(0,-STEP)),("R",(0,STEP))]:
        nr,nc=r+dr,c+dc
        if (nr,nc) not in visited and can_place(nr,nc):
            visited.add((nr,nc))
            parent[(nr,nc)]=(cur,name)
            q.append((nr,nc))

print("reachable count", len(visited))
# check overlap with any 9 pts not the decorative block
for (r,c) in visited:
    footprint = set((rr,cc) for rr in range(r,r+H) for cc in range(c,c+W))
    hits = footprint & set(c9 for c9 in []) 
