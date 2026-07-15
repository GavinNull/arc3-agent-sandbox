"""Compute Hamming distance (cells differing) between edit57/edit40 (both
reachable toggle states) and each of the 3 reference blocks, per slot.
edit40 uses values {5,10}; remap 10->7 before comparing to refs (hypothesis:
10 and 7 play the same 'border/foreground' semantic role, just a different
color id per box)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from util import load_history
from predict import SLOT_STARTS, SLOT_WIDTH, predict_shift, predict_toggle

hist = load_history()
base = hist[0]["prev_grid"]

REF_ROW_RANGES = [(4, 11), (13, 20), (22, 29)]
EDIT57_ROWS = (51, 58)
EDIT40_ROWS = (40, 47)


def block(grid, row_range, s):
    return [list(grid[r][s:s + SLOT_WIDTH]) for r in range(*row_range)]


def remap(b, frm, to):
    return [[to if v == frm else v for v in row] for row in b]


def hamming(a, b):
    return sum(1 for ra, rb in zip(a, b) for x, y in zip(ra, rb) if x != y)


grid = base
count = 0
best = []
for slot_idx, s in enumerate(SLOT_STARTS):
    if slot_idx > 0:
        count += 1
        grid = predict_shift(grid, +1, count)
    ref_blocks = [block(grid, rr, s) for rr in REF_ROW_RANGES]
    u57 = block(grid, EDIT57_ROWS, s)
    u40 = remap(block(grid, EDIT40_ROWS, s), 10, 7)

    tgrid = predict_toggle(grid, count + 1)
    t57 = block(tgrid, EDIT57_ROWS, s) if tgrid else None
    t40 = remap(block(tgrid, EDIT40_ROWS, s), 10, 7) if tgrid else None

    for ri, rb in enumerate(ref_blocks):
        d_u57 = hamming(rb, u57)
        d_u40 = hamming(rb, u40)
        d_t57 = hamming(rb, t57) if t57 else None
        d_t40 = hamming(rb, t40) if t40 else None
        print(f"slot{slot_idx} ref{ri}: u57={d_u57} t57={d_t57} u40={d_u40} t40={d_t40}")
        best.append((d_u57, f"slot{slot_idx} ref{ri} untoggled57"))
        best.append((d_u40, f"slot{slot_idx} ref{ri} untoggled40(remap)"))
        if d_t57 is not None:
            best.append((d_t57, f"slot{slot_idx} ref{ri} toggled57"))
        if d_t40 is not None:
            best.append((d_t40, f"slot{slot_idx} ref{ri} toggled40(remap)"))

best.sort(key=lambda x: x[0])
print("\nTop 5 closest matches (lower=better, 0=exact):")
for d, label in best[:5]:
    print(f"  {d}: {label}")
