import sys
sys.path.insert(0,".")
sys.path.insert(0,"scratch")
import gridenv
from lib import bbox_show

f = gridenv.reset()
g = f.grids[-1]

# flood fill connected components of value in {8,9}
visited = [[False]*64 for _ in range(64)]
comps=[]
from collections import deque
for r in range(64):
    for c in range(64):
        if g[r][c] in (8,9) and not visited[r][c]:
            val=g[r][c]
            q=deque([(r,c)])
            visited[r][c]=True
            cells=[]
            while q:
                cr,cc=q.popleft()
                cells.append((cr,cc))
                for dr,dc in ((1,0),(-1,0),(0,1),(0,-1)):
                    nr,nc=cr+dr,cc+dc
                    if 0<=nr<64 and 0<=nc<64 and not visited[nr][nc] and g[nr][nc]==val:
                        visited[nr][nc]=True
                        q.append((nr,nc))
            rs=[p[0] for p in cells]; cs=[p[1] for p in cells]
            comps.append((val, min(rs),max(rs),min(cs),max(cs), len(cells)))

comps.sort()
for comp in comps:
    print(comp)
print(len(comps))
