"""Offline BFS over the validated wall model (grid0.txt) to enumerate every
reachable block position in each half-maze, and flag dead ends (degree 1) --
candidates for the puzzle's real target, since the play area turned out to
be fully enclosed (rows1-8 / 59-63 are wall, not an escape route)."""
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sim

DELTAS = [(-5, 0), (5, 0), (0, -5), (0, 5)]


def bfs_positions(start, wallcolor):
    seen = {start}
    q = deque([start])
    degree = {}
    while q:
        pos = q.popleft()
        deg = 0
        for d in DELTAS:
            np_ = sim.step_block(pos, d, wallcolor)
            if np_ != pos:
                deg += 1
                if np_ not in seen:
                    seen.add(np_)
                    q.append(np_)
        degree[pos] = deg
    return seen, degree


startL = sim.find_block(0, 32)
startR = sim.find_block(32, 64)
seenL, degL = bfs_positions(startL, 11)
seenR, degR = bfs_positions(startR, 12)
print("LEFT reachable:", len(seenL), "start", startL)
print("dead ends (deg==1):", [p for p, d in degL.items() if d == 1])
print("RIGHT reachable:", len(seenR), "start", startR)
print("dead ends (deg==1):", [p for p, d in degR.items() if d == 1])
