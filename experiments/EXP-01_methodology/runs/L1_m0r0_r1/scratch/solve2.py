import ast
from collections import deque

with open('scratch/frame6.txt', encoding='utf-8-sig') as f:
    content = f.read().strip()
grid = ast.literal_eval(content)
H = len(grid)
W = len(grid[0])
SIZE = 4
STEP = 4

def in_bounds(r, c):
    return 0 <= r and 0 <= c and r+SIZE <= H and c+SIZE <= W

def has_hazard(r, c):
    if not in_bounds(r, c):
        return False
    for rr in range(r, r+SIZE):
        for cc in range(c, c+SIZE):
            if grid[rr][cc] == 8:
                return True
    return False

def walkable(r, c):
    if not in_bounds(r, c):
        return False
    for rr in range(r, r+SIZE):
        for cc in range(c, c+SIZE):
            if grid[rr][cc] not in (5, 10):
                return False
    return True

def step(pos, dr, dc):
    r, c = pos
    if walkable(r+dr, c+dc):
        return (r+dr, c+dc)
    return (r, c)

SPAWN = ((10, 22), (10, 38))

DELTAS = {
    1: ((-STEP, 0), (-STEP, 0)),
    2: ((STEP, 0), (STEP, 0)),
    3: ((0, -STEP), (0, STEP)),
    4: ((0, STEP), (0, -STEP)),
}

def apply_action(state, action):
    l, r = state
    (dlr, dlc), (drr, drc) = DELTAS[action]
    lt = (l[0]+dlr, l[1]+dlc)
    rt = (r[0]+drr, r[1]+drc)
    if has_hazard(*lt) or has_hazard(*rt):
        return SPAWN
    return step(l, dlr, dlc), step(r, drr, drc)

start = ((46, 34), (50, 22))

def target_swap(state):
    l, r = state
    return l == r

def bfs(start, target_fn, max_states=200000):
    q = deque([(start, [])])
    seen = {start}
    while q:
        state, path = q.popleft()
        if target_fn(state):
            return state, path
        for a in (1,2,3,4):
            ns = apply_action(state, a)
            if ns not in seen:
                seen.add(ns)
                q.append((ns, path+[a]))
        if len(seen) > max_states:
            break
    return None, None

st, path = bfs(start, target_swap)
print('swap', st, path)
s = start
for a in path:
    s = apply_action(s, a)
    print(a, s)

# debug: full reachable closure
from collections import deque as dq
seen = {start}
q = dq([start])
while q:
    s = q.popleft()
    for a in (1,2,3,4):
        ns = apply_action(s, a)
        if ns not in seen:
            seen.add(ns)
            q.append(ns)
print('total reachable', len(seen))
matches = [s for s in seen if target_swap(s)]
print('matches', matches[:10], len(matches))

