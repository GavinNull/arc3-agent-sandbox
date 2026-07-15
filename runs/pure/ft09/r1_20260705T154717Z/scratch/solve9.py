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
col_blocks_bot_right=[(36,41),(44,49),(52,57)]

target = [[9,8,9],[8,8,8],[9,8,9]]

f = gridenv.reset()
def build_right(g):
    return [[cellval(g,r0,r1,c0,c1) for (c0,c1) in col_blocks_bot_right] for (r0,r1) in row_blocks_bot]

cur = build_right(f.grids[-1])
print("current right", cur)

for i in range(3):
    for j in range(3):
        if cur[i][j] != target[i][j]:
            r0,r1 = row_blocks_bot[i]
            c0,c1 = col_blocks_bot_right[j]
            y=(r0+r1)//2; x=(c0+c1)//2
            f = gridenv.step("ACTION6", x=x, y=y)
            print(f"clicked ({i},{j}) state={f.state} levels={f.levels_completed} avail={f.available_actions}")

cur2 = build_right(f.grids[-1])
print("after right", cur2)
print("state", f.state, "levels", f.levels_completed, "win_levels", f.win_levels, "avail", f.available_actions)
