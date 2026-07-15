import sys
sys.path.insert(0,".")
sys.path.insert(0,"scratch")
import gridenv

def diff(a,b):
    return [(r,c,a[r][c],b[r][c]) for r in range(64) for c in range(64) if a[r][c]!=b[r][c]]

f = gridenv.reset()
prev = f.grids[-1]
pts = [(46,14),(47,15),(12,12),(6,4),(2,4),(7,9),(41,9),(36,4),(23,25),(18,20)]
for (y,x) in pts:
    f = gridenv.step("ACTION6", x=x, y=y)
    cur = f.grids[-1]
    d = diff(prev,cur)
    print(f"click y={y} x={x} ndiff={len(d)} state={f.state}")
    if d: print(d[:6])
    prev=cur
