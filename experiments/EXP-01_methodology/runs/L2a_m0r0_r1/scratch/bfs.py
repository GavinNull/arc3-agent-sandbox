"""BFS solver over the offline sim (grid0.txt), searching for a path that
gets both blocks (left+right) into the top plaza (row <= 8), starting from
a given current position. Prints the action sequence.
"""
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sim

ACTIONS = ["ACTION1", "ACTION2", "ACTION3", "ACTION4"]


def goal(state):
    (lr, lc), (rr, rc) = state
    return lr <= 8 and rr <= 8


def bfs(startL, startR):
    start = (startL, startR)
    if goal(start):
        return []
    seen = {start}
    q = deque([(start, [])])
    while q:
        state, path = q.popleft()
        if len(path) > 60:
            continue
        posL, posR = state
        for a in ACTIONS:
            dL = sim.MOVES[a]
            dR = (dL[0], -dL[1])
            nl = sim.step_block(posL, dL, 11)
            nr = sim.step_block(posR, dR, 12)
            ns = (nl, nr)
            if ns == state:
                continue
            if ns in seen:
                continue
            seen.add(ns)
            npath = path + [a]
            if goal(ns):
                return npath
            q.append((ns, npath))
    return None


if __name__ == "__main__":
    # current real position (row,col) top-left, from live query
    startL = (49, 19)
    startR = (49, 39)
    path = bfs(startL, startR)
    print("path len", None if path is None else len(path))
    print(path)
