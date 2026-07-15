import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sim2

grid = sim2.load_grid()
startL = sim2.find_block(grid, 0, 32)
startR = sim2.find_block(grid, 32, 64)
print("startL (r,c,h,w)", startL)
print("startR (r,c,h,w)", startR)

DELTAS = [(-4, 0), (4, 0), (0, -4), (0, 4)]


def bfs(pos0, h, w, wallcolor):
    start = (pos0[0], pos0[1])
    seen = {start}
    q = deque([start])
    deg = {}
    while q:
        p = q.popleft()
        d = 0
        for delta in DELTAS:
            np_ = sim2.step_block(grid, p, delta, h, w, wallcolor)
            if np_ != p:
                d += 1
                if np_ not in seen:
                    seen.add(np_)
                    q.append(np_)
        deg[p] = d
    return seen, deg


seenL, degL = bfs(startL, startL[2], startL[3], 6)
seenR, degR = bfs(startR, startR[2], startR[3], 15)
print("LEFT reachable", len(seenL))
print("dead ends", [p for p, d in degL.items() if d == 1])
print("RIGHT reachable", len(seenR))
print("dead ends", [p for p, d in degR.items() if d == 1])
