import sys
sys.path.insert(0,".")
sys.path.insert(0,"scratch")
import gridenv
from collections import Counter

def cellval(g,r0,r1,c0,c1):
    cnt=Counter()
    for r in range(r0,r1+1):
        for c in range(c0,c1+1):
            cnt[g[r][c]]+=1
    v89 = {k:v for k,v in cnt.items() if k in (8,9)}
    return max(v89, key=v89.get)

row_blocks_bot=[(36,41),(44,49),(52,57)]
col_blocks_bot=[(4,9),(12,17),(20,25),(36,41),(44,49),(52,57)]

def build(g):
    mat=[]
    for (r0,r1) in row_blocks_bot:
        row=[]
        for (c0,c1) in col_blocks_bot:
            row.append(cellval(g,r0,r1,c0,c1))
        mat.append(row)
    return mat

f = gridenv.reset()
before = build(f.grids[-1])
print("before"); [print(r) for r in before]

# click row1,col2 (index (1,2)) -> center y=46 x=22
f = gridenv.step("ACTION6", x=22, y=46)
after = build(f.grids[-1])
print("after click row1col2 (x22,y46)")
[print(r) for r in after]
diffs=[(i,j) for i in range(3) for j in range(6) if before[i][j]!=after[i][j]]
print("diff cells", diffs)
