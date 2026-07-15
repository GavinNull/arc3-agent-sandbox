import ast
from pathlib import Path
from collections import deque

def load_grid(path):
    text = Path(path).read_text(encoding="utf-8")
    i = text.find("[")
    return ast.literal_eval(text[i:])

grid = load_grid("scratch/frame15.txt")
H = len(grid)
W = len(grid[0])

def area_open(r, c, size=5):
    if r < 0 or c < 0 or r + size > H or c + size > W:
        return False
    for rr in range(r, r + size):
        for cc in range(c, c + size):
            if grid[rr][cc] != 5:
                return False
    return True

STEP = 5
# obj3 uses normal mapping; obj4 uses horizontally-swapped mapping (per observed mirroring)
DIRS3 = {
    "ACTION1": (-STEP, 0),
    "ACTION2": (STEP, 0),
    "ACTION3": (0, -STEP),
    "ACTION4": (0, STEP),
}
DIRS4 = {
    "ACTION1": (-STEP, 0),
    "ACTION2": (STEP, 0),
    "ACTION3": (0, STEP),
    "ACTION4": (0, -STEP),
}

start3 = (9, 19)
start4 = (39, 44)
target3 = (49, 39)
target4 = (49, 19)

def step_obj(pos, action, dirs):
    dr, dc = dirs[action]
    nxt = (pos[0] + dr, pos[1] + dc)
    if area_open(*nxt):
        return nxt
    return pos

def overlap(p3, p4, size=5):
    r3, c3 = p3
    r4, c4 = p4
    return not (r3 + size <= r4 or r4 + size <= r3 or c3 + size <= c4 or c4 + size <= c3)

start_state = (start3, start4)
goal_state = (target3, target4)

visited = {start_state: None}
q = deque([start_state])
found = None
actions = list(DIRS3.keys())
LIMIT = 20000
cnt = 0
while q and cnt < LIMIT:
    cnt += 1
    cur = q.popleft()
    if cur == goal_state:
        found = cur
        break
    p3, p4 = cur
    for act in actions:
        np3 = step_obj(p3, act, DIRS3)
        np4 = step_obj(p4, act, DIRS4)
        if overlap(np3, np4):
            # collision -> disallow this action (both stay put instead, approximate)
            np3, np4 = p3, p4
        nstate = (np3, np4)
        if nstate not in visited:
            visited[nstate] = (cur, act)
            q.append(nstate)

if goal_state in visited:
    path = []
    cur = goal_state
    while visited[cur] is not None:
        prev, act = visited[cur]
        path.append(act)
        cur = prev
    path.reverse()
    print("FOUND swap path, length", len(path))
    print(path)
else:
    print("goal not reached; states explored:", len(visited))
    # report closest states reached matching target3 alone or target4 alone
    for st in visited:
        if st[0] == target3:
            print("obj3 at target, obj4 at", st[1])
        if st[1] == target4:
            print("obj4 at target, obj3 at", st[0])
