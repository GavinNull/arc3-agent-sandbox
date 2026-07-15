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
    return [[cellval(g,r0,r1,c0,c1) for (c0,c1) in col_blocks_bot] for (r0,r1) in row_blocks_bot]

f = gridenv.reset()
centers=[((r0+r1)//2,(c0+c1)//2) for (r0,r1) in row_blocks_bot for (c0,c1) in col_blocks_bot]
for (y,x) in centers:
    f = gridenv.step("ACTION6", x=x, y=y)

print("state", f.state, "levels", f.levels_completed, "avail", f.available_actions, "actions", f.action_count)
bot = build(f.grids[-1])
[print(r) for r in bot]
