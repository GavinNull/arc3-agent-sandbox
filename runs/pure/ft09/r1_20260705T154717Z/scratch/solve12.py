import sys
sys.path.insert(0,".")
sys.path.insert(0,"scratch")
import gridenv

def diff(a,b):
    return [(r,c,a[r][c],b[r][c]) for r in range(64) for c in range(64) if a[r][c]!=b[r][c]]

f = gridenv.reset()
g = f.grids[-1]
pts2 = [(r,c) for r in range(32,64) for c in range(0,32) if g[r][c]==2]
print("num 2-pixels bottom-left", len(pts2))
print(pts2[:20])

prev = g
for (r,c) in pts2[:10]:
    f = gridenv.step("ACTION6", x=c, y=r)
    cur = f.grids[-1]
    d = diff(prev,cur)
    print(f"click({r},{c}) ndiff={len(d)}")
    prev = cur
