"""For every slot, compute both reachable states of edit57 (untoggled from
history entry 0's prev_grid baseline via simulation with predict.py, and
toggled via predict_toggle) and check for an EXACT match against each of
the 3 reference blocks. Uses only the model (predict.py), no new real
actions, per rule 4 (planning happens in-model)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from util import load_history
from predict import SLOT_STARTS, SLOT_WIDTH, predict_shift, predict_toggle

hist = load_history()
base = hist[0]["prev_grid"]  # initial level-1 grid, slot 0 highlighted

REF_ROW_RANGES = [(4, 11), (13, 20), (22, 29)]
EDIT57_ROWS = (51, 58)
EDIT40_ROWS = (40, 47)


def block(grid, row_range, s):
    return [tuple(grid[r][s:s + SLOT_WIDTH]) for r in range(*row_range)]


# Simulate navigating to each slot using predict_shift (already verified),
# starting from slot 0, then compute the toggled state via predict_toggle.
grid = base
count = 0
for slot_idx, s in enumerate(SLOT_STARTS):
    if slot_idx > 0:
        count += 1
        grid = predict_shift(grid, +1, count)  # ACTION4 moves slot up by 1
    ref_blocks = [block(grid, rr, s) for rr in REF_ROW_RANGES]
    untoggled57 = block(grid, EDIT57_ROWS, s)
    untoggled40 = block(grid, EDIT40_ROWS, s)

    count_t = count + 1
    toggled_grid = predict_toggle(grid, count_t)
    toggled57 = block(toggled_grid, EDIT57_ROWS, s) if toggled_grid else None
    toggled40 = block(toggled_grid, EDIT40_ROWS, s) if toggled_grid else None

    print(f"slot {slot_idx}:")
    for ri, rb in enumerate(ref_blocks):
        print(f"  ref{ri} == untoggled57? {rb == untoggled57}   == toggled57? {rb == toggled57}")
        print(f"  ref{ri} == untoggled40? {rb == untoggled40}   == toggled40? {rb == toggled40}")
