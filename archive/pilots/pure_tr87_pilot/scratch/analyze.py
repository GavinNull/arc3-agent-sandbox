"""Analyze a full frame: extract legend pairs, target banner, current banner.
Usage: python analyze.py   (reads scratch/res.json last result with 'full')
"""
import json, sys
from pathlib import Path
SCR = Path(__file__).resolve().parent

def get_grid():
    r = json.loads((SCR / "res.json").read_text())
    for res in reversed(r["results"]):
        if isinstance(res, dict) and "full" in res:
            return [[int(ch, 16) for ch in line] for line in res["full"]]
    raise SystemExit("no full grid in res.json")

def bitmap(grid, r0, c0, ink):
    """5x5 bitmap: rows r0..r0+4, cols c0..c0+4, 1 where cell==ink."""
    return tuple(tuple(1 if grid[r][c] == ink else 0 for c in range(c0, c0+5)) for r in range(r0, r0+5))

def show(bm):
    return ["".join("#" if v else "." for v in row) for row in bm]

def analyze(grid):
    # legend: 6 pairs. positions: rows 5,14,23 (inner top), cols: a at 13, 7 at 23; second col a at 36, 7 at 46
    pairs = []
    for r0 in (5, 14, 23):
        for ca, c7 in ((13, 23), (36, 46)):
            a_bm = bitmap(grid, r0, ca, 5)
            s_bm = bitmap(grid, r0, c7, 5)
            pairs.append((a_bm, s_bm))
    target = [bitmap(grid, 41, c, 5) for c in (15, 22, 29, 36, 43)]
    current = [bitmap(grid, 52, c, 5) for c in (15, 22, 29, 36, 43)]
    # selector position: find 0-colored box in rows 48
    sel = None
    for i, c in enumerate((15, 22, 29, 36, 43)):
        if grid[48][c] == 0:
            sel = i
    a_glyphs = [p[0] for p in pairs]
    s_glyphs = [p[1] for p in pairs]
    def ident(bm, glyphs):
        for i, g in enumerate(glyphs):
            if g == bm:
                return i
        return None
    print("selector:", sel)
    print("target ids (a-legend):", [ident(t, a_glyphs) for t in target])
    print("current ids (7-legend):", [ident(c, s_glyphs) for c in current])
    print("=> desired current ids == target ids (pair mapping)")
    for i, (a, s) in enumerate(pairs):
        print(f"pair {i}:")
        for la, ls in zip(show(a), show(s)):
            print("  ", la, " ", ls)

if __name__ == "__main__":
    analyze(get_grid())
