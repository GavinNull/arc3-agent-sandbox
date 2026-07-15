"""Offline simulator for the sliding-block maze, built from the static initial grid.

Model (verified against real replay in history.jsonl per methodology rule #2):
- floor = 5, block = 10 (also floor), left-half wall = 11, right-half wall = 12.
- Each half has one 5x5 block. ACTION1..4 slide it by exactly 5 px (up/down/left/right);
  if the destination 5x5 footprint contains any wall cell, the block does not move
  (independently per half -- one half can move while the other is blocked).
- ACTION5 observed as effectively a no-op on position (not yet re-verified this run).
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
GRID = [[int(v) for v in l.split()] for l in (HERE / "grid0.txt").read_text().splitlines()]
R = len(GRID)
C = len(GRID[0])

MOVES = {
    "ACTION1": (-5, 0),
    "ACTION2": (5, 0),
    "ACTION3": (0, -5),
    "ACTION4": (0, 5),
}


def find_block(cmin, cmax):
    rs, cs = [], []
    for r in range(R):
        for c in range(cmin, cmax):
            if GRID[r][c] == 10:
                rs.append(r)
                cs.append(c)
    return min(rs), min(cs)


def region_is_floor(r, c, wallcolor):
    if r < 0 or r + 5 > R or c < 0 or c + 5 > C:
        return False
    for rr in range(r, r + 5):
        for cc in range(c, c + 5):
            if GRID[rr][cc] == wallcolor:
                return False
    return True


def step_block(pos, delta, wallcolor):
    r, c = pos
    nr, nc = r + delta[0], c + delta[1]
    if region_is_floor(nr, nc, wallcolor):
        return (nr, nc)
    return pos


def simulate(actions, startL, startR):
    """Right half has MIRRORED left/right controls (falsified assumption fixed
    live: ACTION4 moved the left block right but the right block left)."""
    posL, posR = startL, startR
    path = [(posL, posR)]
    for a in actions:
        if a not in MOVES:
            path.append((posL, posR))
            continue
        dL = MOVES[a]
        dR = (dL[0], -dL[1])
        posL = step_block(posL, dL, 11)
        posR = step_block(posR, dR, 12)
        path.append((posL, posR))
    return path


if __name__ == "__main__":
    startL = find_block(0, 32)
    startR = find_block(32, 64)
    print("startL", startL, "startR", startR)
    path = simulate(["ACTION1"] * 10, startL, startR)
    for p in path:
        print(p)
