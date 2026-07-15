import json, sys
from collections import Counter, deque
from pathlib import Path

def load(f):
    return json.loads(Path(f).read_text())

def coarse(g):
    rows = []
    for r in range(4, 60, 5):
        row = []
        for c in range(4, 60, 5):
            v = Counter(g[i][j] for i in range(r, r+5) for j in range(c, c+5)).most_common(1)[0][0]
            row.append(v)
        rows.append(row)
    return rows

# directions: to be calibrated. ACTION1 = up (row-1) confirmed.
DIRS = {'ACTION1': (-1,0), 'ACTION2': (1,0), 'ACTION3': (0,-1), 'ACTION4': (0,1)}

def solve(f):
    rows = coarse(load(f))
    floor = set()
    players = []
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            if v in (5, 10):
                floor.add((i, j))
            if v == 10:
                players.append((i, j))
    a, b = players
    start = (a, b)
    def mv(p, d):
        q = (p[0]+d[0], p[1]+d[1])
        return q if q in floor else p
    seen = {start: None}
    dq = deque([start])
    goal = None
    while dq:
        s = dq.popleft()
        if s[0] == s[1]:
            goal = s
            break
        for name, d in DIRS.items():
            ns = (mv(s[0], d), mv(s[1], d))
            if ns not in seen:
                seen[ns] = (s, name)
                dq.append(ns)
    if goal is None:
        print("NO SOLUTION")
        return
    path = []
    s = goal
    while seen[s]:
        s, name = seen[s]
        path.append(name)
    path.reverse()
    print(len(path))
    Path('scratch/plan.txt').write_text('\n'.join(path) + '\n')

if __name__ == '__main__':
    solve(sys.argv[1])
