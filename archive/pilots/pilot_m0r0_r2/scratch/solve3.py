import json, sys
from collections import deque
from pathlib import Path

def solve(fp, goals, free_ok=(5, 10), death=(), start_override=None):
    g = json.loads(Path(fp).read_text())
    H, W = len(g), len(g[0])
    cells = [(r, c) for r in range(H) for c in range(W) if g[r][c] == 10]
    lcells = [(r, c) for r, c in cells if c < 32]
    rcells = [(r, c) for r, c in cells if c >= 32]
    if start_override:
        p1, p2 = start_override
        S = 4
    else:
        p1 = (min(r for r, c in lcells), min(c for r, c in lcells))
        S = max(r for r, c in lcells) - p1[0] + 1
        p2 = (min(r for r, c in rcells), min(c for r, c in rcells))
    print(f"agents {p1} {p2} size {S}")

    def probe(r, c):
        if r < 0 or c < 0 or r + S > H or c + S > W: return 'wall'
        k = 'free'
        for i in range(r, r + S):
            for j in range(c, c + S):
                v = g[i][j]
                if v in death: return 'death'
                if v not in free_ok: k = 'wall'
        return k

    ACTS = {"ACTION1": ((-S, 0), (-S, 0)), "ACTION2": ((S, 0), (S, 0)),
            "ACTION3": ((0, -S), (0, S)), "ACTION4": ((0, S), (0, -S))}
    start = (p1, p2)
    prev = {start: None}
    q = deque([start])
    goal = None
    while q:
        s = q.popleft()
        if goals(s):
            goal = s; break
        a, b = s
        for name, (d1, d2) in ACTS.items():
            na = (a[0] + d1[0], a[1] + d1[1])
            nb = (b[0] + d2[0], b[1] + d2[1])
            ka, kb = probe(*na), probe(*nb)
            if ka == 'death' or kb == 'death': continue
            na2 = na if ka == 'free' else a
            nb2 = nb if kb == 'free' else b
            ns = (na2, nb2)
            if ns == s or ns in prev: continue
            prev[ns] = (s, name)
            q.append(ns)
    if not goal:
        print("no solution"); return None
    path = []
    s = goal
    while prev[s]:
        s, name = prev[s]
        path.append(name)
    path.reverse()
    print(f"{len(path)} moves -> {goal}")
    Path("scratch/plan.txt").write_text("\n".join(path) + "\n")
    return path
