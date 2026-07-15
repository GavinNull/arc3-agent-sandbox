import json, sys
from collections import deque
from pathlib import Path

def solve(fp, semantics="stay", free_colors=(5,)):
    g = json.loads(Path(fp).read_text())
    H, W = len(g), len(g[0])
    cells = [(r, c) for r in range(H) for c in range(W) if g[r][c] == 10]
    lcells = [(r, c) for r, c in cells if c < 32]
    rcells = [(r, c) for r, c in cells if c >= 32]
    p1 = (min(r for r, c in lcells), min(c for r, c in lcells))
    S = max(r for r, c in lcells) - p1[0] + 1  # agent size = step
    p2 = (min(r for r, c in rcells), min(c for r, c in rcells))
    print(f"agents {p1} {p2} size {S}")

    def free(r, c, me, other):
        if r < 0 or c < 0 or r + S > H or c + S > W: return False
        for i in range(r, r + S):
            for j in range(c, c + S):
                v = g[i][j]
                if v not in free_colors and not (me[0] <= i < me[0]+S and me[1] <= j < me[1]+S) and not (other[0] <= i < other[0]+S and other[1] <= j < other[1]+S):
                    return False
        return True

    ACTS = {"ACTION1": ((-S, 0), (-S, 0)), "ACTION2": ((S, 0), (S, 0)),
            "ACTION3": ((0, -S), (0, S)), "ACTION4": ((0, S), (0, -S))}
    start = (p1, p2)
    prev = {start: None}
    q = deque([start])
    goal = None
    while q:
        s = q.popleft()
        a, b = s
        if a == b:
            goal = s; break
        for name, (d1, d2) in ACTS.items():
            na = (a[0] + d1[0], a[1] + d1[1])
            nb = (b[0] + d2[0], b[1] + d2[1])
            ok_a = free(na[0], na[1], a, b)
            ok_b = free(nb[0], nb[1], b, a)
            if semantics == "stay":
                na2 = na if ok_a else a
                nb2 = nb if ok_b else b
            else:
                if not (ok_a and ok_b): continue
                na2, nb2 = na, nb
            if (na2, nb2) == s: continue
            ns = (na2, nb2)
            if ns not in prev:
                prev[ns] = (s, name)
                q.append(ns)
    if not goal:
        print("no solution", semantics); return None
    path = []
    s = goal
    while prev[s]:
        s, name = prev[s]
        path.append(name)
    path.reverse()
    print(f"{semantics}: {len(path)} moves, meet at {goal[0]}")
    return path

if __name__ == "__main__":
    fp = sys.argv[1]
    fc = tuple(int(x) for x in sys.argv[2].split(",")) if len(sys.argv) > 2 else (5,)
    for sem in ["both", "stay"]:
        p = solve(fp, sem, fc)
        if p:
            Path(f"scratch/plan_{sem}.txt").write_text("\n".join(p) + "\n")
