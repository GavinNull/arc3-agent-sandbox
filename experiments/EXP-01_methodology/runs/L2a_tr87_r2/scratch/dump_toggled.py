"""Dump the edit57/edit40 blocks for a slot AFTER a toggle (from a given
history entry's next_grid), plus the 3 ref blocks, for visual comparison."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from util import load_history
from predict import SLOT_STARTS, SLOT_WIDTH, find_highlight_slot

hist = load_history()
entry_idx = int(sys.argv[1])
grid = hist[entry_idx]["next_grid"]
slot_idx = find_highlight_slot(grid)
s = SLOT_STARTS[slot_idx]

REF_ROW_RANGES = [(4, 11), (13, 20), (22, 29)]
EDIT57_ROWS = (51, 58)
EDIT40_ROWS = (40, 47)


def block(row_range):
    return [grid[r][s:s + SLOT_WIDTH] for r in range(*row_range)]


print(f"entry {entry_idx}: slot {slot_idx} cols {s}-{s+SLOT_WIDTH-1}")
for ri, rr in enumerate(REF_ROW_RANGES):
    print(f"ref{ri}:")
    for row in block(rr):
        print(" ", row)
print("edit57 (toggled):")
for row in block(EDIT57_ROWS):
    print(" ", row)
print("edit40 (toggled? or unchanged):")
for row in block(EDIT40_ROWS):
    print(" ", row)
