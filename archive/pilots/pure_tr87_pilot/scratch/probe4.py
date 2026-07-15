"""Probe level 4: cycle the 2-glyph panel, record word states; compare to banner substrings."""
import json
from pathlib import Path
from send import send
from solver2 import to_grid, canon, bitmap, panel_glyphs, runs, last_full

def word(grid):
    return tuple(panel_glyphs(grid, 10, 41, 14))

res = send([["step", "ACTION1", "full"]])[0]
grid = to_grid(res)
# banners
(tc, tw), = runs(grid, 43, 3)
a_word = panel_glyphs(grid, 43, tc, tw)
(ec, ew), = runs(grid, 52, 3)
s_word = panel_glyphs(grid, 52, ec, ew)
glyph_names = {}
def nm(g):
    if g not in glyph_names:
        glyph_names[g] = chr(ord('A') + len(glyph_names))
    return glyph_names[g]
print("a-banner:", [nm(g) for g in a_word])
print("7-banner:", [nm(g) for g in s_word])
w0 = word(grid)
print("panel now:", [nm(g) for g in w0])
seen = [w0]
for k in range(10):
    r = send([["step", "ACTION1", "full"]])[0]
    g = to_grid(r)
    w = word(g)
    if w in seen:
        print(f"cycle length {len(seen)} at press {k}; repeat of index {seen.index(w)}")
        break
    seen.append(w)
    print(f"press {k}:", [nm(x) for x in w])
