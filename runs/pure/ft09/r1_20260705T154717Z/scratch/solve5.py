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
prev = f.grids[-1]
for (y,x) in centers:
    f = gridenv.step("ACTION6", x=x, y=y)
    cur = f.grids[-1]
    d = diff(prev,cur)
    print(f"click y={y} x={x} ndiff={len(d)}")
    if d:
        print(d[:10])
    prev = cur
