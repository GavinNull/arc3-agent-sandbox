import ast
from pathlib import Path
from collections import deque, Counter

def load_grid(path):
    text = Path(path).read_text(encoding="utf-8")
    idx = text.index("[")
    return ast.literal_eval(text[idx:].strip())

grid = load_grid(r"C:\Users\12729\Desktop\arc3-bench\experiments\EXP-01_methodology\runs\L1_m0r0_r2\scratch\frame2.txt")

colors = Counter()
for row in grid:
    for v in row:
        colors[v]+=1
print("colors:", colors)

H=len(grid); W=len(grid[0])

def cell_open(r,c):
    if r<0 or c<0 or r+5>H or c+5>W:
        return False
    for i in range(r,r+5):
        for j in range(c,c+5):
            if grid[i][j] not in (5,10):
                return False
    return True

# scan all lattice anchors r,c in range(0,60,1) intersect mod? we don't assume mod5 offset, try all offsets 0..4
best=None
for offr in range(5):
    for offc in range(5):
        lattice=set()
        for r in range(offr, H-4, 5):
            for c in range(offc, W-4, 5):
                if cell_open(r,c):
                    lattice.add((r,c))
        if lattice:
            print(offr,offc,len(lattice), min(lattice), max(lattice))
