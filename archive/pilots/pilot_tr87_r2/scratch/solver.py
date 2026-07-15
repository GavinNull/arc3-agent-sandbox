"""Generic level solver for game_B.

Board layout (constant across observed levels):
- Legend in top area (rows 0-33): pairs of tiles (key block -> value block)
  joined by a 3-cell connector of the separator color. Tiles are 7 rows high,
  width a multiple of 7; each 7x7 subtile holds a 5x5 glyph.
- Input panel at rows 40-46, output panel at rows 51-57. Input panel border
  color == key tile color; output panel border == value tile color.
- Output has one 7-wide slot per expected glyph; a cursor (color 0) sits under
  the current slot. ACTION1/2 cycle the slot glyph (7 options), ACTION4/3 move
  the cursor right/left with wraparound.
- Win: every slot shows a glyph that is a dihedral transform of the expected
  value glyph for that position.
"""
import json
import sys
from util import run, frame, glyph, show

def rot(p):
    return tuple(tuple(r) for r in zip(*p[::-1]))

def mir(p):
    return tuple(tuple(r[::-1]) for r in p)

TRANSFORMS = []
for i in range(4):
    def make(i=i, m=False):
        def f(p):
            for _ in range(i):
                p = rot(p)
            return mir(p) if m else p
        return f
    TRANSFORMS.append(make(i, False))
    TRANSFORMS.append(make(i, True))

def variants(p):
    return {T(p) for T in TRANSFORMS}

def components(g, color, r0, r1):
    seen = set()
    boxes = []
    for r in range(r0, r1):
        for c in range(64):
            if g[r][c] == color and (r, c) not in seen:
                st = [(r, c)]
                seen.add((r, c))
                cells = []
                while st:
                    y, x = st.pop()
                    cells.append((y, x))
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = y + dy, x + dx
                        if r0 <= ny < r1 and 0 <= nx < 64 and g[ny][nx] == color and (ny, nx) not in seen:
                            seen.add((ny, nx))
                            st.append((ny, nx))
                rs = [y for y, _ in cells]
                cs = [x for _, x in cells]
                boxes.append((min(rs), min(cs), max(rs), max(cs)))
    return boxes

def tile_glyphs(g, box, color):
    """Split a legend tile block into 5x5 glyphs (1 per 7-wide subtile)."""
    r, c0, _, c1 = box
    n = (c1 - c0 + 1) // 7
    out = []
    for i in range(n):
        base = c0 + 7 * i
        out.append(tuple(tuple(0 if g[r + 1 + y][base + 1 + x] == color else 1
                               for x in range(5)) for y in range(5)))
    return out

def panel_glyphs(g, row, color):
    """Glyphs in a bottom panel starting at border row `row`."""
    # find panel horizontal extent
    cs = [c for c in range(64) if g[row][c] == color]
    c0, c1 = min(cs), max(cs)
    n = (c1 - c0 + 1) // 7  # slots of width 7 within border
    out = []
    cols = []
    for i in range(n):
        base = c0 + 1 + 7 * i
        out.append(tuple(tuple(0 if g[row + 1 + y][base + x] == color else 1
                               for x in range(5)) for y in range(5)))
        cols.append(base)
    return out, cols

def parse(g):
    sep = g[63][0]  # not reliable; use g[34][0] as bottom bg
    bot_bg = g[34][0]
    top_bg = g[0][0]
    in_color = g[40][4] if g[40][4] != bot_bg else g[40][8]
    # input panel border color: scan row 40
    row40 = [c for c in g[40] if c != bot_bg]
    in_color = row40[0]
    row51 = [c for c in g[51] if c != bot_bg]
    out_color = row51[0]
    # legend tiles
    kboxes = components(g, in_color, 0, 33)
    vboxes = components(g, out_color, 0, 33)
    kboxes = [b for b in kboxes if b[2] - b[0] == 6]
    vboxes = [b for b in vboxes if b[2] - b[0] == 6]
    # pair by rows and adjacency: key and value tile on same row band,
    # value follows key (order key->value by connector between them).
    pairs = []
    for kb in kboxes:
        # find value box on same row whose col range is nearest to kb
        same = [vb for vb in vboxes if vb[0] == kb[0]]
        # connector sits between key right edge and value left edge (or v left of k)
        best = None
        for vb in same:
            gap = vb[1] - kb[3] if vb[1] > kb[3] else kb[1] - vb[3]
            if gap == 4:  # 3-cell connector + borders
                if best is None or gap < best[0]:
                    best = (gap, vb)
        if best:
            pairs.append((tile_glyphs(g, kb, in_color), tile_glyphs(g, best[1], out_color)))
    ins, _ = panel_glyphs(g, 40, in_color)
    outs, ocols = panel_glyphs(g, 51, out_color)
    return pairs, ins, outs, ocols

def segment(ins, pairs):
    """DP: segment input glyph list into key blocks; return expected value glyph lists."""
    n = len(ins)
    memo = {}
    def go(i):
        if i == n:
            return [[]]
        if i in memo:
            return memo[i]
        res = []
        for keys, vals in pairs:
            L = len(keys)
            if i + L > n:
                continue
            ok_fwd = all(ins[i + j] in variants(keys[j]) for j in range(L))
            ok_rev = all(ins[i + j] in variants(keys[L - 1 - j]) for j in range(L))
            if ok_fwd or ok_rev:
                for rest in go(i + L):
                    cand = [list(vals)] + rest
                    if cand not in res:
                        res.append(cand)
        memo[i] = res
        return res
    return go(0)

def cursor_col(g):
    for row in (48, 49):
        for c in range(64):
            if g[row][c] == 0:
                return c
    return None

def level_of(out):
    for line in out.splitlines():
        if 'level:' in line and '->' in line.split('level:')[1]:
            return True
    return False

def solve():
    g = frame()
    pairs, ins, outs, ocols = parse(g)
    print(f"pairs={[(len(k),len(v)) for k,v in pairs]} inputs={len(ins)} slots={len(outs)}")
    segs = segment(ins, pairs)
    # keep segmentations whose total value length == slot count
    segs = [s for s in segs if sum(len(b) for b in s) == len(outs)]
    print(f"valid segmentations: {len(segs)}")
    if not segs:
        print("NO SEGMENTATION"); return False
    # acceptance sets per slot: union over segmentations (they should agree mostly)
    acc = [set() for _ in outs]
    for s in segs:
        pos = 0
        for block in s:
            for v in block:
                acc[pos] |= variants(v)
                pos += 1
    cols = ocols
    def cur_slot(gg):
        c = cursor_col(gg)
        return cols.index(c) if c in cols else None
    s = cur_slot(g)
    # order slots to visit: start at current, go right
    order = sorted(range(len(cols)), key=lambda x: (x - s) % len(cols))
    for slot in order:
        # navigate
        while True:
            cs = cur_slot(g)
            if cs == slot:
                break
            d = (slot - cs) % len(cols)
            out = run('act', 'ACTION4' if d <= len(cols) // 2 else 'ACTION3')
            if level_of(out):
                print("LEVEL CHANGE during nav"); return True
            g = frame()
        if glyph(g, 52, cols[slot]) in acc[slot]:
            print(f"slot{slot} ok(pre)")
            continue
        done = False
        for i in range(8):
            out = run('act', 'ACTION1')
            if level_of(out):
                print(f"WIN during slot{slot} cycle")
                return True
            g = frame()
            if glyph(g, 52, cols[slot]) in acc[slot]:
                print(f"slot{slot} ok after {i+1}")
                done = True
                break
        if not done:
            print(f"slot{slot} NO MATCH")
            return False
    print("all slots set, no win signal yet?")
    return None

if __name__ == '__main__':
    r = solve()
    print("result:", r)
    print(run('state').split('budget')[0])
