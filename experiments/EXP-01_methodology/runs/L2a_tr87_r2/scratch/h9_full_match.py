"""Match all 5 slots' 7 template states (from templates.json) against ALL
12 legend glyphs (both families) and the 5 wide-block sub-glyphs, using
color-invariant shape matching (cell==5 -> 1, else 0) with rotation/flip,
to find a clean 1:1 slot<->glyph assignment."""
from __future__ import annotations
import sys, json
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

row_bands = [4, 13, 22]
col_starts = [12, 22, 35, 45]
legend_shapes = {}
for rb in row_bands:
    for cs in col_starts:
        b7 = block(g0, rb, cs, 7, 7)
        inner = [row[1:6] for row in b7[1:6]]
        legend_shapes[f"r{rb}c{cs}"] = to_shape(inner)

wide_shapes = {}
for i in range(5):
    cs = 14 + i * 7
    b7 = block(g0, 40, cs, 7, 7)
    inner = [row[1:6] for row in b7[1:6]]
    wide_shapes[f"wide{i}@{cs}"] = to_shape(inner)

all_candidates = {**legend_shapes, **wide_shapes}

with open(Path(__file__).resolve().parent / "templates.json", encoding="utf-8") as fh:
    all_templates = json.load(fh)

print("=== per-slot template matches against ALL legend+wide glyphs ===")
matches_summary = {}
for slot_str, templates in all_templates.items():
    slot = int(slot_str)
    matches_summary[slot] = {}
    for idx, t in enumerate(templates):
        inner = t[1:6]
        shape = to_shape(inner)
        variants = transforms(shape)
        hits = [cname for cname, cshape in all_candidates.items()
                for vname, v in variants.items() if v == cshape]
        hits = sorted(set(hits))
        matches_summary[slot][idx] = hits
        print(f"slot{slot} idx{idx}: {hits if hits else 'NO MATCH'}")
    print()

# Try to find a 1:1 assignment: for each slot, which single idx has a match
# not claimed by other slots at other indices (report ambiguity if any).
print("=== summary: per-slot idx with any match ===")
for slot, idxmap in matches_summary.items():
    hits = [(idx, names) for idx, names in idxmap.items() if names]
    print(f"slot{slot}: matching idxs = {hits}")
