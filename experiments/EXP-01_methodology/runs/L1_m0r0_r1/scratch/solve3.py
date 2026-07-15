import ast
from collections import deque

with open('scratch/frame10.txt', encoding='utf-8-sig') as f:
    content = f.read().strip()
grid = ast.literal_eval(content)
H = len(grid)
W = len(grid[0])
SIZE = 4
STEP = 4
HAZARD_COLOR = 9

def in_bounds(r, c):
    return 0 <= r and 0 <= c and r+SIZE <= H and c+SIZE <= W

def has_hazard(r, c):
    if not in_bounds(r, c):
        return False
    for rr in range(r, r+SIZE):
        for cc in range(c, c+SIZE):
            if grid[rr][cc] == HAZARD_COLOR:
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

SPAWN = ((22, 10), (30, 42))

DELTAS = {
    1: ((-STEP, 0), (-STEP, 0)),
    2: ((STEP, 0), (STEP, 0)),
    3: ((0, -STEP), (0, STEP)),
    4: ((0, STEP), (0, -STEP)),
}

def apply_action(state, action):
    l, r = state
    (dlr, dlc), (drr, drc) = DELTAS[action]
    return step(l, dlr, dlc), step(r, drr, drc)

start = SPAWN

def target_overlap(state):
    l, r = state
    return l == r

def bfs(start, target_fn, max_states=300000):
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

st, path = bfs(start, target_overlap)
print('overlap', st, path)
s = start
for a in (path or []):
    s = apply_action(s, a)
    print(a, s)

seen = {start}
q = deque([start])
while q:
    s = q.popleft()
    for a in (1,2,3,4):
        ns = apply_action(s, a)
        if ns not in seen:
            seen.add(ns)
            q.append(ns)
print('total reachable', len(seen))
close = [s for s in seen if abs(s[0][0]-s[1][0])+abs(s[0][1]-s[1][1]) <= 8]
print('close states', len(close))
print(sorted(close, key=lambda s: abs(s[0][0]-s[1][0])+abs(s[0][1]-s[1][1]))[:20])
