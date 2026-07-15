"""Generic two-maze mirrored-block simulator, parameterized per level.

Verified rules so far (level 1 and level 2, both matched real replay):
- left block responds to ACTION1-4 as up/down/left/right directly.
- right block responds to ACTION1/2 the same (up/down), but ACTION3/4 are
  mirrored (ACTION3 moves it right, ACTION4 moves it left).
- step size == block size (5 for level 1, 4 for level 2).
- win condition (level 1, confirmed): the two blocks meet/collide in a shared
  open row-band that bridges both halves (no wall between col31/32 there).
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_grid(path="grid0.txt"):
    lines = (HERE / path).read_text().splitlines()
    return [[int(v) for v in l.split()] for l in lines]


def find_block(grid, cmin, cmax, value=10):
    rs, cs = [], []
    for r, row in enumerate(grid):
        for c in range(cmin, cmax):
            if row[c] == value:
                rs.append(r)
                cs.append(c)
    return min(rs), min(cs), max(rs) - min(rs) + 1, max(cs) - min(cs) + 1


MOVES = {
    "ACTION1": (-1, 0),
    "ACTION2": (1, 0),
    "ACTION3": (0, -1),
    "ACTION4": (0, 1),
}


class Sim:
    def __init__(self, grid, step, wallL, wallR, block_h, block_w):
        self.grid = grid
        self.R = len(grid)
        self.C = len(grid[0])
        self.step = step
        self.wallL = wallL
        self.wallR = wallR
        self.h = block_h
        self.w = block_w

    def region_ok(self, r, c, wallcolor):
        if r < 0 or r + self.h > self.R or c < 0 or c + self.w > self.C:
            return False
        for rr in range(r, r + self.h):
            for cc in range(c, c + self.w):
                v = self.grid[rr][cc]
                if v == wallcolor or v == 8:  # 8 = hazard tile, resets level on contact
                    return False
        return True

    def move_one(self, pos, delta, wallcolor):
        r, c = pos
        nr, nc = r + delta[0] * self.step, c + delta[1] * self.step
        if self.region_ok(nr, nc, wallcolor):
            return (nr, nc)
        return pos

    def apply(self, state, action):
        posL, posR = state
        if action not in MOVES:
            return state
        dL = MOVES[action]
        dR = (dL[0], -dL[1])
        nl = self.move_one(posL, dL, self.wallL)
        nr = self.move_one(posR, dR, self.wallR)
        return (nl, nr)

    def simulate(self, actions, start):
        s = start
        path = [s]
        for a in actions:
            s = self.apply(s, a)
            path.append(s)
        return path
