import ast
from pathlib import Path
from collections import deque

def load_grid(path):
    text = Path(path).read_text(encoding="utf-8")
    i = text.find("[")
    return ast.literal_eval(text[i:])

grid = load_grid("scratch/frame5.txt")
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

start = (49, 19)  # left block anchor
STEP = 5
DIRS = {
    "ACTION1": (-STEP, 0),
    "ACTION2": (STEP, 0),
    "ACTION3": (0, -STEP),
    "ACTION4": (0, STEP),
}

visited = {start: None}
q = deque([start])
frontier_targets = []
while q:
    cur = q.popleft()
    for act, (dr, dc) in DIRS.items():
        nxt = (cur[0] + dr, cur[1] + dc)
        if nxt in visited:
            continue
        if area_open(*nxt):
            visited[nxt] = (cur, act)
            q.append(nxt)

print("reachable cells:", len(visited))
rows = sorted(set(p[0] for p in visited))
cols = sorted(set(p[1] for p in visited))
print("row range:", min(rows), max(rows))
print("col range:", min(cols), max(cols))

# find cells closest to top (row0 border) and bottom (row63 border)
top = min(visited, key=lambda p: p[0])
bottom = max(visited, key=lambda p: p[0])
print("topmost reachable:", top)
print("bottommost reachable:", bottom)

def path_to(target):
    acts = []
    cur = target
    while visited[cur] is not None:
        prev, act = visited[cur]
        acts.append(act)
        cur = prev
    acts.reverse()
    return acts

print("path to topmost:", path_to(top))
print("path to bottommost:", path_to(bottom))
