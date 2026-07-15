import ast
from pathlib import Path
from collections import deque

def load_grid(path):
    text = Path(path).read_text(encoding="utf-8")
    idx = text.index("[")
    return ast.literal_eval(text[idx:].strip())

grid = load_grid(r"C:\Users\12729\Desktop\arc3-bench\experiments\EXP-01_methodology\runs\L1_m0r0_r2\scratch\l1_frame7.txt")
H=len(grid); W=len(grid[0])
BLOCK=4
FLOOR={5,10,8}  # treat marker dots(8) as passable floor too? test both ways

def cell_open(r,c,floor_set):
    if r<0 or c<0 or r+BLOCK>H or c+BLOCK>W:
        return False
    for i in range(r,r+BLOCK):
        for j in range(c,c+BLOCK):
            if grid[i][j] not in floor_set:
                return False
    return True

for floor_set in ({5,10}, {5,10,8}):
    lattice=set()
    for r in range(2, H-BLOCK+1, BLOCK):
        for c in range(2, W-BLOCK+1, BLOCK):
            if cell_open(r,c,floor_set):
                lattice.add((r,c))
    print(floor_set, "lattice size", len(lattice))

# use richer floor set including 8 (dots overlay on floor, likely passable)
floor_set = {5,10,8}
lattice=set()
for r in range(0, H-BLOCK+1, 1):
    for c in range(0, W-BLOCK+1, 1):
        pass
# actually need to determine correct offset; scan all offsets mod4
best=[]
for offr in range(BLOCK):
    for offc in range(BLOCK):
        lat=set()
        for r in range(offr,H-BLOCK+1,BLOCK):
            for c in range(offc,W-BLOCK+1,BLOCK):
                if cell_open(r,c,floor_set):
                    lat.add((r,c))
        best.append((len(lat),offr,offc,lat))
best.sort(reverse=True)
for l,offr,offc,lat in best[:5]:
    print(offr,offc,l)

l,offr,offc,lat = best[0]
lattice = lat
# remove suspected trap cells that teleported us back to start
lattice.discard((34,18))
lattice.discard((38,42))
lattice.discard((30,18))
lattice.discard((34,42))
for bad in [(38,10),(38,50),(38,18),(38,42)]:
    lattice.discard(bad)
print("using offset",offr,offc,"size",len(lattice))

posA=(10,22)
posB=(10,38)

def neighbors(pos):
    r,c=pos
    for dr,dc in [(-BLOCK,0),(BLOCK,0),(0,-BLOCK),(0,BLOCK)]:
        np=(r+dr,c+dc)
        if np in lattice:
            yield np

def apply_action(state, action):
    a,b = state
    ar,ac=a; br,bc=b
    na,nb=a,b
    if action=='UP':
        cand_a=(ar-BLOCK,ac); cand_b=(br-BLOCK,bc)
    elif action=='DOWN':
        cand_a=(ar+BLOCK,ac); cand_b=(br+BLOCK,bc)
    elif action=='LEFT_A':
        cand_a=(ar,ac-BLOCK); cand_b=(br,bc+BLOCK)
    elif action=='RIGHT_A':
        cand_a=(ar,ac+BLOCK); cand_b=(br,bc-BLOCK)
    if cand_a in lattice: na=cand_a
    if cand_b in lattice: nb=cand_b
    return (na,nb)

actions=['UP','DOWN','LEFT_A','RIGHT_A']
names={'UP':'ACTION1','DOWN':'ACTION2','LEFT_A':'ACTION3','RIGHT_A':'ACTION4'}

start=(posA,posB)
# search for any state where the two blocks are adjacent (touching, gap 0) - i.e. |ar-br|==0 and |ac-bc|==BLOCK, or vice versa
def adjacent(state):
    (ar,ac),(br,bc)=state
    if ar==br and abs(ac-bc)==BLOCK:
        return True
    if ac==bc and abs(ar-br)==BLOCK:
        return True
    return False

visited={start:None}
q=deque([start])
found=None
while q:
    cur=q.popleft()
    if adjacent(cur) and cur!=start:
        found=cur
        break
    for act in actions:
        nxt=apply_action(cur,act)
        if nxt==cur: continue
        if nxt not in visited:
            visited[nxt]=(cur,act)
            q.append(nxt)

if found is None:
    print("no adjacent state found")
else:
    path=[]
    cur=found
    while visited[cur] is not None:
        prev,act=visited[cur]
        path.append(act)
        cur=prev
    path.reverse()
    print("adjacent path len", len(path), [names[a] for a in path], "target", found)
