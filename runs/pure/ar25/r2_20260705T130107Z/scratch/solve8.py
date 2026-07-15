"""Level 8 downsampled (3x3 block) search with bitmasks.

Block grid 21x21. Objects: A (snake), B (H). Mirrors at block coords mx,my
(wall centers cx=3*mx+1, cy=3*my+1). Images: id, h, v, hv with clipping.
Constraints: bs ⊆ union(images) ∪ holes(my); every union cell ∈ bs ∪ bands;
direct copies fully onscreen. Rank by stray count (cells in bands not bs).
"""
import json
from pathlib import Path

bs_px = set(map(tuple, json.load(open("level8_bs.json"))))
g = json.loads(Path("last_grid.json").read_text())
fives = set()
for y in range(63):
    for x in range(63):
        if g[y][x] == '5':
            fives.add((x, y))
s = set(fives); ch = True
while ch:
    ch = False
    for y in range(63):
        for x in range(63):
            if (x, y) not in s and (x-1, y) in s and (x+1, y) in s and (x, y-1) in s and (x, y+1) in s:
                s.add((x, y)); ch = True

def blocks(cells):
    return {(x // 3, y // 3) for x, y in cells}

A = blocks({(x, y) for x, y in s if x >= 45})
B = blocks({(x, y) for x, y in s if x < 45})
BS = blocks(bs_px)
N = 21
def idx(b): return b[1] * N + b[0]
def mask(cells): return sum(1 << idx(c) for c in cells)
BSM = mask(BS)
ALLM = (1 << (N * N)) - 1
HOLES_X = [8, 16]  # block cols of hwall holes (24//3, 49//3)

def norm(S):
    mx = min(x for x, y in S); my = min(y for x, y in S)
    return [(x - mx, y - my) for x, y in S]
A = norm(A); B = norm(B)
AW = max(x for x, y in A); AH = max(y for x, y in A)
BW = max(x for x, y in B); BH = max(y for x, y in B)

results = []
for mx in range(N):
    colband = mask({(mx, y) for y in range(N)}) if 0 <= mx < N else 0
    for my in range(N):
        rowband = mask({(x, my) for x in range(N)})
        holes = mask({(hx, my) for hx in HOLES_X})
        allowed = BSM | colband | rowband
        # candidate placements per shape: all four images within allowed
        def cands(S, W, H):
            out = []
            for dx in range(0, N - W):
                for dy in range(0, N - H):
                    p = [(x + dx, y + dy) for x, y in S]
                    u = 0
                    ok = True
                    for x, y in p:
                        for q, r in ((x, y), (2*mx - x, y), (x, 2*my - y), (2*mx - x, 2*my - y)):
                            if 0 <= q < N and 0 <= r < N:
                                bit = 1 << (r * N + q)
                                if not (allowed & bit):
                                    ok = False; break
                                u |= bit
                        if not ok:
                            break
                    if ok:
                        out.append((dx, dy, u))
            return out
        ca = cands(A, AW, AH)
        if not ca:
            continue
        cb = cands(B, BW, BH)
        if not cb:
            continue
        for dxa, dya, ua in ca:
            for dxb, dyb, ub in cb:
                u = ua | ub | holes
                if BSM & ~u:
                    continue
                stray = bin(u & ~BSM).count("1")
                results.append((stray, mx, my, dxa, dya, dxb, dyb))
results.sort()
for r in results[:20]:
    print(r)
print("total", len(results))
