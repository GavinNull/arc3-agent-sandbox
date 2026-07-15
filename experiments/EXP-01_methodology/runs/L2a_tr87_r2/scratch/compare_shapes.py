"""Compare FOREGROUND SHAPE (is this cell a pattern pixel: value in {5,7,10}?)
between the 3 reference boxes and the two editable boxes, per slot, ignoring
color/background differences (2 vs 3). Also compares each ref box against
itself across slots to sanity check dimensions."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from util import load_history
from predict import SLOT_STARTS, SLOT_WIDTH

hist = load_history()
grid = hist[0]["prev_grid"]

REF_ROW_RANGES = [(4, 11), (13, 20), (22, 29)]
EDIT57_ROWS = (51, 58)
EDIT40_ROWS = (40, 47)
PATTERN_VALS = {5, 7, 10}


def shape(grid, row_range, col_start, col_w):
    out = []
    for r in range(*row_range):
        out.append(tuple(1 if grid[r][c] in PATTERN_VALS else 0
                          for c in range(col_start, col_start + col_w)))
    return tuple(out)


def shape_match(a, b):
    total = sum(len(row) for row in a)
    same = sum(1 for ra, rb in zip(a, b) for x, y in zip(ra, rb) if x == y)
    return same, total


for si, s in enumerate(SLOT_STARTS):
    ref_shapes = [shape(grid, rr, s, SLOT_WIDTH) for rr in REF_ROW_RANGES]
    e57 = shape(grid, EDIT57_ROWS, s, SLOT_WIDTH)
    e40 = shape(grid, EDIT40_ROWS, s, SLOT_WIDTH)
    print(f"=== slot {si} (cols {s}-{s+SLOT_WIDTH-1}) ===")
    for ri, rs in enumerate(ref_shapes):
        m57, t = shape_match(rs, e57)
        m40, _ = shape_match(rs, e40)
        print(f"  ref{ri} shape vs edit57 shape: {m57}/{t}   vs edit40 shape: {m40}/{t}")
