import ast
from collections import deque

with open('scratch/frame1.txt', encoding='utf-8-sig') as f:
    content = f.read().strip()
grid = ast.literal_eval(content)
H = len(grid)
W = len(grid[0])

def walkable(r, c):
    if r < 0 or c < 0 or r+5 > H or c+5 > W:
        return False
    for rr in range(r, r+5):
        for cc in range(c, c+5):
            if grid[rr][cc] not in (5, 10):
                return False
    return True

def step(pos, dr, dc):
    r, c = pos
    if walkable(r+dr, c+dc):
        return (r+dr, c+dc)
    return (r, c)

# ACTION1 = both UP; ACTION2 = both DOWN
# ACTION3 = left LEFT, right RIGHT (outward); ACTION4 = left RIGHT, right LEFT (inward)
def apply_action(state, action):
    l, r = state
    if action == 1:
        return step(l, -5, 0), step(r, -5, 0)
    if action == 2:
        return step(l, 5, 0), step(r, 5, 0)
    if action == 3:
        return step(l, 0, -5), step(r, 0, 5)
    if action == 4:
        return step(l, 0, 5), step(r, 0, -5)

start = ((39, 19), (44, 39))

# BFS over states with 4 actions, target: both pieces within gap rows 9-13 (meeting corridor)
def bfs(start, target_fn, max_depth=25):
    q = deque([(start, [])])
    seen = {start}
    while q:
        state, path = q.popleft()
        if target_fn(state):
            return state, path
        if len(path) >= max_depth:
            continue
        for a in (1,2,3,4):
            ns = apply_action(state, a)
            if ns not in seen:
                seen.add(ns)
                q.append((ns, path+[a]))
    return None, None

def target(state):
    l, r = state
    return 9 <= l[0] <= 13 and 9 <= r[0] <= 13 and l[1] < 32 <= r[1] or True

# try target: left col>=32 and right col<32 (swapped)
def target_swap(state):
    l, r = state
    return l[1] >= 32 and r[1] < 32

st, path = bfs(start, target_swap, max_depth=40)
print('swap target', st, path)

# full enumeration
seen = {start}
q = deque([start])
while q:
    state = q.popleft()
    for a in (1,2,3,4):
        ns = apply_action(state, a)
        if ns not in seen:
            seen.add(ns)
            q.append(ns)
print('total reachable states', len(seen))
lcols = set(s[0][1] for s in seen)
rcols = set(s[1][1] for s in seen)
lrows = set(s[0][0] for s in seen)
rrows = set(s[1][0] for s in seen)
print('left cols reachable', sorted(lcols))
print('right cols reachable', sorted(rcols))
print('left rows reachable', sorted(lrows))
print('right rows reachable', sorted(rrows))
for s in sorted(seen):
    print(s)


