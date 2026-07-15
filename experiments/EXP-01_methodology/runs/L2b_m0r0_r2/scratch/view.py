"""Print a grid compactly, and a diff between two grids."""
from __future__ import annotations

import json
import sys
from pathlib import Path

SCRATCH = Path(__file__).resolve().parent
STATES_DIR = SCRATCH / "states"

CHARS = "0123456789ABCDEF"


def load(h: str):
    return json.loads((STATES_DIR / f"{h}.json").read_text(encoding="utf-8"))


def render(grid, bbox=None):
    rows = range(len(grid))
    cols = range(len(grid[0]))
    if bbox:
        r0, r1, c0, c1 = bbox
        rows = range(r0, r1)
        cols = range(c0, c1)
    lines = []
    for r in rows:
        lines.append("".join(CHARS[grid[r][c]] for c in cols))
    return "\n".join(lines)


def bounding_box_nonzero(grid, bg=0):
    rmin = rmax = cmin = cmax = None
    for r, row in enumerate(grid):
        for c, v in enumerate(row):
            if v != bg:
                if rmin is None or r < rmin:
                    rmin = r
                if rmax is None or r > rmax:
                    rmax = r
                if cmin is None or c < cmin:
                    cmin = c
                if cmax is None or c > cmax:
                    cmax = c
    if rmin is None:
        return None
    return rmin, rmax + 1, cmin, cmax + 1


def diff(g1, g2):
    cells = []
    for r in range(len(g1)):
        for c in range(len(g1[0])):
            if g1[r][c] != g2[r][c]:
                cells.append((r, c, g1[r][c], g2[r][c]))
    return cells


def value_counts(grid):
    from collections import Counter
    c = Counter()
    for row in grid:
        for v in row:
            c[v] += 1
    return dict(sorted(c.items()))


if __name__ == "__main__":
    h = sys.argv[1]
    g = load(h)
    bb = bounding_box_nonzero(g)
    print("bbox:", bb)
    print("value_counts:", value_counts(g))
    print(render(g, bb))
