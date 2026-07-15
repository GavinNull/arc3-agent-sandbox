"""Chain-aware solver: legend hops key->value may pass through intermediate
colors; translate input glyph sequence until output panel color is reached."""
import sys
from util import run, frame, glyph, show
from solver import (rot, mir, TRANSFORMS, variants, components, tile_glyphs,
                    panel_glyphs, cursor_col, level_of)

def parse(g):
    bot_bg = g[36][0] if g[36][0] != g[0][0] else g[37][0]
    top_bg = g[0][0]
    bot_bg = g[40][0]
    in_color = next(c for c in g[40] if c != bot_bg)
    out_color = next(c for c in g[51] if c != bot_bg)
    # all legend tile boxes by color
    colors = set()
    for r in range(0, 36):
        for c in range(64):
            if g[r][c] not in (top_bg, 0):
                colors.add(g[r][c])
    colors.discard(5)  # ink
    boxes = []
    for col in colors:
        for b in components(g, col, 0, 36):
            if b[2] - b[0] == 6 and (b[3] - b[1] + 1) % 7 == 0:
                boxes.append((b, col))
    hops = []
    for (kb, kc) in boxes:
        for (vb, vc) in boxes:
            if kb[0] == vb[0] and vb[1] - kb[3] == 4:
                hops.append((tile_glyphs(g, kb, kc), kc,
                             tile_glyphs(g, vb, vc), vc))
    ins, _ = panel_glyphs(g, 40, in_color)
    outs, ocols = panel_glyphs(g, 51, out_color)
    return hops, in_color, out_color, ins, outs, ocols

def translate(seq, color, hops, out_color, depth=0):
    if color == out_color:
        return {tuple(seq)}
    if depth > 4:
        return set()
    n = len(seq)
    memo = {}
    def go(i):
        if i == n:
            return [([], None)]
        if i in memo:
            return memo[i]
        res = []
        for keys, kc, vals, vc in hops:
            if kc != color:
                continue
            L = len(keys)
            if i + L > n:
                continue
            fwd = all(seq[i + j] in variants(keys[j]) for j in range(L))
            rev = all(seq[i + j] in variants(keys[L - 1 - j]) for j in range(L))
            if fwd or rev:
                for rest, rvc in go(i + L):
                    if rvc is not None and rvc != vc:
                        continue
                    res.append((list(vals) + rest, vc))
        memo[i] = res
        return res
    out = set()
    for mid, vc in go(0):
        out |= translate(mid, vc, hops, out_color, depth + 1)
    return out

def solve():
    g = frame()
    hops, in_color, out_color, ins, outs, ocols = parse(g)
    print(f"hops: {[(kc,len(k),'->',vc,len(v)) for k,kc,v,vc in hops]}")
    print(f"in_color={in_color} out_color={out_color} inputs={len(ins)} slots={len(outs)}")
    finals = [s for s in translate(ins, in_color, hops, out_color)
              if len(s) == len(outs)]
    print(f"final candidate sequences: {len(finals)}")
    if not finals:
        print("NO TRANSLATION")
        return False
    acc = [set() for _ in outs]
    for s in finals:
        for j, v in enumerate(s):
            acc[j] |= variants(v)
    cols = ocols
    def cur_slot(gg):
        c = cursor_col(gg)
        return cols.index(c) if c in cols else None
    s0 = cur_slot(g)
    order = sorted(range(len(cols)), key=lambda x: (x - s0) % len(cols))
    for slot in order:
        while True:
            cs = cur_slot(g)
            if cs == slot:
                break
            d = (slot - cs) % len(cols)
            out = run('act', 'ACTION4' if d <= len(cols) // 2 else 'ACTION3')
            if level_of(out):
                print("LEVEL CHANGE during nav")
                return True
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
    print("all slots set, no win yet")
    return None

if __name__ == '__main__':
    print("result:", solve())
    print(run('state').split('budget')[0])
