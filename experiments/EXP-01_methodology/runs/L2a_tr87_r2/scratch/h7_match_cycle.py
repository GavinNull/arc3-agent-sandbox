"""Match slot0's 7 rotating templates (idx0-6, captured raw in h6 output,
hardcoded here) against: (a) the 6 seven-family legend glyphs, (b) the
wide-block sub-glyph0 (the presumed 'target' for slot0), using
color-invariant shape matching with rotation/flip, to find which rotation
index (if any) is the 'correct' target for slot0."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from util import load_history

hist = load_history()
g0 = hist[0]["prev_grid"]

def block(grid, r0, c0, h, w):
    return [row[c0:c0+w] for row in grid[r0:r0+h]]

def to_shape(b):
    return tuple(tuple(1 if v == 5 else 0 for v in row) for row in b)

def transforms(shape):
    variants = {}
    s = shape
    variants['id'] = s
    variants['fliplr'] = tuple(tuple(reversed(r)) for r in s)
    variants['flipud'] = tuple(reversed(s))
    variants['flipud_lr'] = tuple(reversed(variants['fliplr']))
    return variants

# legend 7-family glyphs (col22, col45) x 3 row bands, inner 5x5
row_bands = [4, 13, 22]
legend_shapes = {}
for rb in row_bands:
    for cs in (22, 45):
        b7 = block(g0, rb, cs, 7, 7)
        inner = [row[1:6] for row in b7[1:6]]
        legend_shapes[f"r{rb}c{cs}"] = to_shape(inner)

# wide-block sub-glyph0 (10-family) for reference, inner 5x5 -- note DIFFERENT
# color palette (5/10) so direct shape compare still valid (shape=color5 mask)
wb = block(g0, 40, 14, 7, 7)
wide0_shape = to_shape([row[1:6] for row in wb[1:6]])

templates_raw = [
 [[7,7,7,7,7],[5,5,5,5,5],[7,5,7,7,5],[7,5,7,7,5],[7,5,5,5,5],[7,7,7,7,5],[7,7,7,7,7]],
 [[7,7,7,7,7],[7,7,5,7,7],[5,5,5,5,5],[5,7,5,7,5],[5,5,5,5,5],[7,7,5,7,7],[7,7,7,7,7]],
 [[7,7,7,7,7],[5,5,5,5,7],[5,7,7,5,5],[5,7,7,7,5],[5,5,7,7,5],[7,5,5,5,5],[7,7,7,7,7]],
 [[7,7,7,7,7],[7,7,5,7,7],[5,5,5,5,5],[5,7,7,7,5],[5,7,7,7,5],[5,5,5,5,5],[7,7,7,7,7]],
 [[7,7,7,7,7],[5,5,5,5,5],[5,7,7,7,5],[5,5,5,5,5],[7,5,7,5,7],[7,5,5,5,7],[7,7,7,7,7]],
 [[7,7,7,7,7],[7,7,5,5,5],[7,7,5,7,5],[5,5,5,5,5],[5,7,5,7,7],[5,5,5,7,7],[7,7,7,7,7]],
 [[7,7,7,7,7],[5,5,5,5,5],[5,7,5,7,5],[5,7,5,5,5],[5,7,7,7,5],[5,5,5,5,5],[7,7,7,7,7]],
]

for idx, t in enumerate(templates_raw):
    inner = t[1:6]  # strip top/bottom border rows -> 5x5
    shape = to_shape(inner)
    variants = transforms(shape)
    hits_legend = [(name, cs) for cs, cshape in legend_shapes.items()
                   for name, v in variants.items() if v == cshape]
    hits_wide0 = [name for name, v in variants.items() if v == wide0_shape]
    print(f"idx{idx}: legend_matches={hits_legend} wide0_match={hits_wide0}")
