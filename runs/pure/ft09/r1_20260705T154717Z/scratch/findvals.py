import gridenv
f = gridenv.reset()
g = f.grids[-1]
from collections import Counter
cnt = Counter()
for r in g:
    cnt.update(r)
print(cnt)
# print coordinates of value 2
pts = [(r,c) for r in range(64) for c in range(64) if g[r][c]==2]
print(len(pts))
print(pts[:40])
