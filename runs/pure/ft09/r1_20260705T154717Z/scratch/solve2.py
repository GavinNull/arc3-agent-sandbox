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
    v89 = {k:v for k,v in cnt.items() if k in (8,9)}
    return max(v89, key=v89.get)

row_blocks_top=[(2,7),(10,15),(18,23)]
row_blocks_bot=[(36,41),(44,49),(52,57)]
col_blocks_top=[(4,9),(12,17),(20,25),(38,43),(46,51),(54,59)]
col_blocks_bot=[(4,9),(12,17),(20,25),(36,41),(44,49),(52,57)]

def build(g, row_blocks, col_blocks):
    mat=[]
    for (r0,r1) in row_blocks:
        row=[]
        for (c0,c1) in col_blocks:
            row.append(cellval(g,r0,r1,c0,c1))
        mat.append(row)
    return mat

f = gridenv.reset()
g = f.grids[-1]
top = build(g,row_blocks_top,col_blocks_top)
bot = build(g,row_blocks_bot,col_blocks_bot)
print("TOP")
for row in top: print(row)
print("BOT")
for row in bot: print(row)

mismatches=[]
for i in range(3):
    for j in range(6):
        if top[i][j]!=bot[i][j]:
            r0,r1=row_blocks_bot[i]
            c0,c1=col_blocks_bot[j]
            mismatches.append(((r0+r1)//2,(c0+c1)//2))
print("mismatch click points (y,x)", mismatches)

for (y,x) in mismatches:
    f = gridenv.step("ACTION6", x=x, y=y)
    print(f"click x={x} y={y} -> state {f.state} actions {f.action_count} levels {f.levels_completed}")

g2 = f.grids[-1]
bot2 = build(g2,row_blocks_bot,col_blocks_bot)
print("BOT after")
for row in bot2: print(row)
print("state", f.state, f.levels_completed, f.win_levels, f.available_actions)
