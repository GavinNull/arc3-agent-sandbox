import ast
from collections import deque

with open('scratch/frame1.txt', encoding='utf-8-sig') as f:
    content = f.read().strip()
grid = ast.literal_eval(content)
H = len(grid)
W = len(grid[0])

def walkable(r, c, wallcolor=None):
    for rr in range(r, r+5):
        for cc in range(c, c+5):
            if rr < 0 or rr >= H or cc < 0 or cc >= W:
                return False
            if grid[rr][cc] not in (5, 10):
                return False
    return True

def bfs(start, target_fn):
    q = deque([start])
    prev = {start: None}
    moves = [(-5,0,'UP'), (5,0,'DOWN'), (0,-5,'LEFT'), (0,5,'RIGHT')]
    found = None
    while q:
        cur = q.popleft()
        if target_fn(cur):
            found = cur
            break
        for dr,dc,name in moves:
            nr, nc = cur[0]+dr, cur[1]+dc
            if (nr,nc) in prev:
                continue
            if walkable(nr, nc):
                prev[(nr,nc)] = (cur, name)
                q.append((nr,nc))
    if found is None:
        print('visited', len(prev), 'no target found; rows', min(p[0] for p in prev), max(p[0] for p in prev), 'cols', min(p[1] for p in prev), max(p[1] for p in prev))
        return None, None
    path = []
    cur = found
    while prev[cur] is not None:
        p, name = prev[cur]
        path.append(name)
        cur = p
    path.reverse()
    return path, found

left_start = (39, 19)
right_start = (44, 39)

lpath, lfound = bfs(left_start, lambda p: p[1] >= 32)
print('left crosses to right side:', lfound, lpath)
rpath, rfound = bfs(right_start, lambda p: p[1] <= 27)
print('right crosses to left side:', rfound, rpath)
