import sys
sys.path.insert(0,".")
sys.path.insert(0,"scratch")
import gridenv
from lib import bbox_show, show
from collections import Counter

def cellval(g,r0,r1,c0,c1):
    cnt=Counter()
    for r in range(r0,r1+1):
        for c in range(c0,c1+1):
            cnt[g[r][c]]+=1
    # return most common among {8,9}
    v89 = {k:v for k,v in cnt.items() if k in (8,9)}
    return max(v89, key=v89.get)

row_blocks_top=[(2,7),(10,15),(18,23)]
row_blocks_bot=[(36,41),(44,49),(52,57)]
col_blocks=[(4,9),(12,17),(20,25),(38,43),(46,51),(54,59)]
centers=[(4,6),(12,14),(20,22)]  # row centers top offset? we'll compute click centers separately

def build(g, row_blocks):
    mat=[]
    for (r0,r1) in row_blocks:
        row=[]
        for (c0,c1) in col_blocks:
            row.append(cellval(g,r0,r1,c0,c1))
        mat.append(row)
    return mat

f = gridenv.reset()
g = f.grids[-1]
top = build(g,row_blocks_top)
bot = build(g,row_blocks_bot)
print("TOP TARGET")
for row in top: print(row)
print("BOTTOM CURRENT")
for row in bot: print(row)

mismatches=[]
for i in range(3):
    for j in range(6):
        if top[i][j]!=bot[i][j]:
            mismatches.append((i,j))
print("mismatches", mismatches)
