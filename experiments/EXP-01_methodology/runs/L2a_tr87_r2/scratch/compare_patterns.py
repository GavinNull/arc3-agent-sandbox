"""Compare, for each slot, the {5,7} editable box (rows 51-57) and the
{5,10} editable box (rows 40-46) against the 3 reference boxes (rows
4-10, 13-19, 22-28), restricted to that slot's column range. Uses the
initial (pre-edit) grid from history.jsonl entry 0's prev_grid. Prints
only compact match/mismatch summaries, never full grids."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from util import load_history
from predict import SLOT_STARTS, SLOT_WIDTH

hist = load_history()
grid = hist[0]["prev_grid"]  # initial grid, level 1, before any edits

REF_ROW_RANGES = [(4, 11), (13, 20), (22, 29)]   # 3 reference boxes
EDIT57_ROWS = (51, 58)   # {5,7} box
EDIT40_ROWS = (40, 47)   # {5,10} box


def sub(grid, row_range, col_start, col_w):
    out = []
    for r in range(*row_range):
        out.append(tuple(grid[r][col_start:col_start + col_w]))
    return tuple(out)


def normalize(block, keep_vals):
    """Map values not in keep_vals to None (background), keep others as-is,
    to allow shape comparison ignoring color-encoding differences."""
    return tuple(tuple(v if v in keep_vals else None for v in row) for row in block)


for si, s in enumerate(SLOT_STARTS):
    ref_blocks = [sub(grid, rr, s, SLOT_WIDTH) for rr in REF_ROW_RANGES]
    edit57 = sub(grid, EDIT57_ROWS, s, SLOT_WIDTH)
    edit40 = sub(grid, EDIT40_ROWS, s, SLOT_WIDTH)

    print(f"=== slot {si} (cols {s}-{s+SLOT_WIDTH-1}) ===")
    for ri, rb in enumerate(ref_blocks):
        # compare edit57 (values 5/7) against ref pattern reduced to binary via
        # treating value==7 as 1, value==5 as 0, anything else as background;
        # for ref block, since it may contain 10 too, try mapping 7->1,5->0,10->?
        match57 = sum(1 for rr in range(len(edit57)) for cc in range(len(edit57[0]))
                      if edit57[rr][cc] == rb[rr][cc])
        total = len(edit57) * len(edit57[0])
        print(f"  ref{ri} vs edit57(5/7 box): exact-cell-match {match57}/{total}")

        match40 = sum(1 for rr in range(len(edit40)) for cc in range(len(edit40[0]))
                      if edit40[rr][cc] == rb[rr][cc])
        total40 = len(edit40) * len(edit40[0])
        print(f"  ref{ri} vs edit40(5/10 box): exact-cell-match {match40}/{total40}")
