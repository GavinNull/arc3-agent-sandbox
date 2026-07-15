import sys
sys.path.insert(0,".")
sys.path.insert(0,"scratch")
import gridenv

def diff(a,b):
    return [(r,c,a[r][c],b[r][c]) for r in range(64) for c in range(64) if a[r][c]!=b[r][c]]

row_blocks_bot=[(36,41),(44,49),(52,57)]
col_blocks_bot=[(4,9),(12,17),(20,25),(36,41),(44,49),(52,57)]
centers=[((r0+r1)//2,(c0+c1)//2) for (r0,r1) in row_blocks_bot for (c0,c1) in col_blocks_bot]

f = gridenv.reset()
for (y,x) in centers:
    f = gridenv.step("ACTION6", x=x, y=y)
prev = f.grids[-1]
# now click same cell again (row0 col3) which is now 8
f = gridenv.step("ACTION6", x=38, y=38)
cur = f.grids[-1]
d = diff(prev,cur)
print("re-click ndiff", len(d))
print(d[:10])
print("state", f.state, f.levels_completed, f.available_actions)
