"""Print small 7x5 sub-blocks (safe size) for a given slot: the 3 reference
blocks and the two editable blocks, so we can see exact per-cell values."""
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

slot_idx = int(sys.argv[1])
s = SLOT_STARTS[slot_idx]


def block(row_range):
    return [grid[r][s:s + SLOT_WIDTH] for r in range(*row_range)]


print(f"slot {slot_idx} cols {s}-{s+SLOT_WIDTH-1}")
for ri, rr in enumerate(REF_ROW_RANGES):
    print(f"ref{ri}:")
    for row in block(rr):
        print(" ", row)
print("edit57 (5/7 box):")
for row in block(EDIT57_ROWS):
    print(" ", row)
print("edit40 (5/10 box):")
for row in block(EDIT40_ROWS):
    print(" ", row)
