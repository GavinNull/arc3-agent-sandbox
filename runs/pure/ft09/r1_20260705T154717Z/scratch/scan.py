import sys
sys.path.insert(0,".")
sys.path.insert(0,"scratch")
import gridenv

def diff(a,b):
    return [(r,c,a[r][c],b[r][c]) for r in range(64) for c in range(64) if a[r][c]!=b[r][c]]

f = gridenv.reset()
prev = f.grids[-1]
for y in range(0,32,2):
    for x in range(0,32,2):
        f = gridenv.step("ACTION6", x=x, y=y)
        cur = f.grids[-1]
        d = diff(prev,cur)
        if d:
            print(f"CHANGE at y={y} x={x} ndiff={len(d)}")
        prev = cur
print("done scan, actions used", f.action_count, "state", f.state)
