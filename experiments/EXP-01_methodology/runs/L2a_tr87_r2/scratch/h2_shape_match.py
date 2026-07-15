"""Color-invariant shape comparison: treat cell==5 as foreground(1), any
other value as background(0). Compare toggle-box inner 5x5 shapes (both
their initial state AND their toggled/alternate state) against:
  (a) legend glyph inner 5x5 crops (12 glyphs, stripping the 1-cell 10-border)
  (b) wide-block (rows 40-46) sub-glyph inner crops
looking for exact matches (and also flips/rotations) to identify the true
target pattern per slot. No full grids ever printed."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from util import load_history
from predict import KNOWN_MASKS, SLOT_STARTS

hist = load_history()
g0 = hist[0]["prev_grid"]

def block(grid, r0, c0, h, w):
    return [row[c0:c0+w] for row in grid[r0:r0+h]]

def to_shape(b):
    return tuple(tuple(1 if v == 5 else 0 for v in row) for row in b)

def transforms(shape):
    rows = len(shape); cols = len(shape[0])
    variants = {}
    s = shape
    variants['id'] = s
    variants['fliplr'] = tuple(tuple(reversed(r)) for r in s)
    variants['flipud'] = tuple(reversed(s))
    variants['flipud_lr'] = tuple(reversed(variants['fliplr']))
    if rows == cols:
        # rotations
        def rot90(m):
            return tuple(zip(*m[::-1]))
        r1 = rot90(s)
        r2 = rot90(r1)
        r3 = rot90(r2)
        variants['rot90'] = r1
        variants['rot180'] = r2
        variants['rot270'] = r3
    return variants

# legend glyphs: 12 of them, 7x7, border row/col all value 10 -> inner 5x5
row_bands = [4, 13, 22]
col_starts = [12, 22, 35, 45]
legend_shapes = {}
for rb in row_bands:
    for cs in col_starts:
        b7 = block(g0, rb, cs, 7, 7)
        inner = [row[1:6] for row in b7[1:6]]
        legend_shapes[f"r{rb}c{cs}"] = to_shape(inner)

# wide block rows 40-46, cols 14-48 (35 wide). Try slicing into 5 glyphs of
# width 7 (35/5=7) matching legend glyph width, inner = strip border -> 5x5
wide_shapes = {}
for i in range(5):
    cs = 14 + i * 7
    b7 = block(g0, 40, cs, 7, 7)
    inner = [row[1:6] for row in b7[1:6]]
    wide_shapes[f"wide{i}@{cs}"] = to_shape(inner)

# toggle boxes: full is 5 wide x 7 tall; strip top/bottom border rows -> 5x5
# initial state, and also the "toggled" (alternate) state via KNOWN_MASKS.
def toggle_box_shapes():
    out = {}
    for idx, s in enumerate(SLOT_STARTS):
        b = block(g0, 51, s, 7, 5)
        inner_init = b[1:6]  # 5 rows x5 cols
        out[f"slot{idx}_init"] = to_shape(inner_init)
        # apply mask to get alternate state
        import copy
        alt = copy.deepcopy(b)
        for (r, dc) in KNOWN_MASKS[idx]:
            rr = r - 51
            v = alt[rr][dc]
            alt[rr][dc] = 7 if v == 5 else 5
        inner_alt = alt[1:6]
        out[f"slot{idx}_alt"] = to_shape(inner_alt)
    return out

tb_shapes = toggle_box_shapes()

def find_matches(name, shape, candidates):
    variants = transforms(shape)
    hits = []
    for cname, cshape in candidates.items():
        for vname, v in variants.items():
            if v == cshape:
                hits.append((cname, vname))
    return hits

print("=== toggle box shapes vs legend glyphs ===")
for name, shape in tb_shapes.items():
    hits = find_matches(name, shape, legend_shapes)
    print(f"{name}: {hits if hits else 'no match'}")

print("\n=== toggle box shapes vs wide-block sub-glyphs ===")
for name, shape in tb_shapes.items():
    hits = find_matches(name, shape, wide_shapes)
    print(f"{name}: {hits if hits else 'no match'}")

print("\n=== legend glyphs vs wide-block sub-glyphs (sanity: are legend and wide same iconset?) ===")
for name, shape in wide_shapes.items():
    hits = find_matches(name, shape, legend_shapes)
    print(f"{name}: {hits if hits else 'no match'}")
