import sys
sys.path.insert(0,".")
sys.path.insert(0,"scratch")
import gridenv

def diff(a,b):
    return [(r,c,a[r][c],b[r][c]) for r in range(64) for c in range(64) if a[r][c]!=b[r][c]]

f = gridenv.reset()
prev = f.grids[-1]
f = gridenv.step("ACTION6", x=22, y=46)
cur = f.grids[-1]
d = diff(prev,cur)
print("ndiff", len(d))
print(d[:50])
