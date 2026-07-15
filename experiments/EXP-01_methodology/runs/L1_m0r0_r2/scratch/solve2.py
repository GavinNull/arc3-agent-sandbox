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
DIRS = {
    "ACTION1": (-STEP, 0),
    "ACTION2": (STEP, 0),
    "ACTION3": (0, -STEP),
    "ACTION4": (0, STEP),
}

def bfs(start):
    visited = {start: None}
    q = deque([start])
    while q:
        cur = q.popleft()
        for act, (dr, dc) in DIRS.items():
            nxt = (cur[0] + dr, cur[1] + dc)
            if nxt in visited:
                continue
            if area_open(*nxt):
                visited[nxt] = (cur, act)
                q.append(nxt)
    return visited

sets = {}
for name, start in [("obj3", (9, 19)), ("obj4", (39, 44))]:
    v = bfs(start)
    sets[name] = set(v.keys())
    print(name, "reachable count", len(v))

print("identical sets?", sets["obj3"] == sets["obj4"])
print("obj3-only", sets["obj3"] - sets["obj4"])
print("obj4-only", sets["obj4"] - sets["obj3"])
