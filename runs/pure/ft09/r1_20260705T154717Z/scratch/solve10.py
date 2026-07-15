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
row_blocks_top=[(2,7),(10,15),(18,23)]
col_blocks_top=[(4,9),(12,17),(20,25),(38,43),(46,51),(54,59)]

target = [[9,8,9],[8,8,8],[9,8,9]]

f = gridenv.reset()
def build(g, rows, cols):
    return [[cellval(g,r0,r1,c0,c1) for (c0,c1) in cols] for (r0,r1) in rows]

top = build(f.grids[-1], row_blocks_top, col_blocks_top)
print("top full", top)

# apply same right-quadrant fix
col_blocks_bot_right=[(36,41),(44,49),(52,57)]
def build_right(g):
    return [[cellval(g,r0,r1,c0,c1) for (c0,c1) in col_blocks_bot_right] for (r0,r1) in row_blocks_bot]
cur = build_right(f.grids[-1])
for i in range(3):
    for j in range(3):
        if cur[i][j] != target[i][j]:
            r0,r1 = row_blocks_bot[i]; c0,c1=col_blocks_bot_right[j]
            f = gridenv.step("ACTION6", x=(c0+c1)//2, y=(r0+r1)//2)

full_bot = build(f.grids[-1], row_blocks_bot, col_blocks_bot)
print("bottom full after", full_bot)
print("state", f.state, f.levels_completed, f.available_actions)
