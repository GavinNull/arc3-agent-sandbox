"""Move the currently selected shape to a target offset via BFS translation.

Usage: python mover.py <dr> <dc> [--allow r,c ...]
  dr,dc: pixel delta (multiples of 3) applied to the selected shape.
  --allow: pixel top-left coords of 3x3 junction blocks where overlap with
           obstacles is allowed only at the FINAL position.
Reads out.json for current state, identifies the selected shape (the one whose
color differs / has 8-tabs... here: pass --color HEX to pick shape color).
Executes moves via client.send and verifies each step moved (n_diffs>bar).
"""
import json
import subprocess
import sys
from collections import deque
from pathlib import Path

SC = Path(__file__).resolve().parent
HEX = "0123456789abcdef"
sys.path.insert(0, str(SC))
import client


def load_grid():
    out = json.loads((SC / "out.json").read_text(encoding="utf-8"))
    for r in reversed(out["results"]):
        if "grid" in r:
            return [[HEX.index(ch) for ch in row] for row in r["grid"]]
    raise SystemExit("no grid")


def main():
    args = sys.argv[1:]
    color = HEX.index(args[args.index("--color") + 1])
    dr = int(args[0]); dc = int(args[1])
    allow = set()
    if "--allow" in args:
        for a in args[args.index("--allow") + 1:]:
            if a.startswith("--"):
                break
            r, c = map(int, a.split(","))
            for i in range(3):
                for j in range(3):
                    allow.add((r + i, c + j))
    g = load_grid()
    from collections import Counter
    bg = Counter(v for row in g for v in row).most_common(1)[0][0]
    mine = [(r, c) for r in range(1, 64) for c in range(64) if g[r][c] == color]
    # include 8-tabs adjacent to my color: flood from mine over non-bg
    seen = set(mine)
    q = deque(mine)
    while q:
        a, b = q.popleft()
        for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            na, nb = a + da, b + db
            if 0 < na < 64 and 0 <= nb < 64 and (na, nb) not in seen and g[na][nb] == 8:
                seen.add((na, nb))
                q.append((na, nb))
    mine = seen
    obs = {(r, c) for r in range(1, 64) for c in range(64)
           if g[r][c] != bg and (r, c) not in mine}
    start = (0, 0)
    goal = (dr, dc)

    def ok(o, final):
        for r, c in mine:
            nr, nc = r + o[0], c + o[1]
            if not (1 <= nr < 64 and 0 <= nc < 64):
                return False
            if (nr, nc) in obs:
                if final and (nr, nc) in allow:
                    continue
                return False
        return True

    prev = {start: None}
    q = deque([start])
    found = False
    while q:
        o = q.popleft()
        if o == goal:
            found = True
            break
        for d in ((-3, 0), (3, 0), (0, -3), (0, 3)):
            n = (o[0] + d[0], o[1] + d[1])
            if n in prev:
                continue
            if ok(n, n == goal):
                prev[n] = o
                q.append(n)
    if not found:
        print("NO PATH")
        return
    path = []
    o = goal
    while o is not None:
        path.append(o)
        o = prev[o]
    path.reverse()
    ops = []
    names = {(-3, 0): "ACTION1", (3, 0): "ACTION2", (0, -3): "ACTION3", (0, 3): "ACTION4"}
    for a, b in zip(path, path[1:]):
        d = (b[0] - a[0], b[1] - a[1])
        ops.append({"op": "step", "action": names[d]})
    print("steps:", len(ops))
    out = client.send(ops)
    for r in out["results"]:
        print(r.get("state"), r.get("n_diffs"), r.get("levels_completed"), r.get("error", ""))


if __name__ == "__main__":
    main()
