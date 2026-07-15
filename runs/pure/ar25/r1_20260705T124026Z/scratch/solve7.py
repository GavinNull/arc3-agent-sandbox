import json
from pathlib import Path

g = json.loads((Path(__file__).parent / "grid.json").read_text())[-1]

# block-level (21x21) sets
bset = set()
for R in range(21):
    for C in range(21):
        if any(g[R*3+i][C*3+j] == 11 for i in range(3) for j in range(3)):
            bset.add((R, C))

Z = [(13,19),(14,19),(15,18),(15,19),(16,18),(17,17),(17,18),(18,17),(19,17)]
B = [(16,6),(16,8),(17,5),(17,6),(17,7),(17,8),(17,9),(18,5),(18,6),(18,7),(18,8),(18,9),(19,6),(19,8)]
WH0, WV0 = 5, 3   # current wall block positions (h-wall row, v-wall col)

bl = sorted(bset)
bidx = {b: i for i, b in enumerate(bl)}
FULL = (1 << len(bl)) - 1

def images(cells, wh, wv):
    out = set()
    for (r, c) in cells:
        for rr in (r, 2*wh - r):
            for cc in (c, 2*wv - c):
                if 0 <= rr <= 20 and 0 <= cc <= 20:
                    out.add((rr, cc))
    return out

def mask(cells):
    m = 0
    for cell in cells:
        if cell in bidx:
            m |= 1 << bidx[cell]
    return m

def placements(piece, wh, wv):
    rs = [p[0] for p in piece]; cs = [p[1] for p in piece]
    res = []
    for dr in range(-min(rs), 20 - max(rs) + 1):
        for dc in range(-min(cs), 20 - max(cs) + 1):
            cells = [(r + dr, c + dc) for (r, c) in piece]
            m = mask(images(cells, wh, wv))
            res.append((abs(dr) + abs(dc), m))
    res.sort()
    return res

best = None
for wh in range(21):
    for wv in range(21):
        wcost = abs(wh - WH0) + abs(wv - WV0)
        if best and wcost >= best[0]:
            continue
        pz = placements(Z, wh, wv)
        pb = placements(B, wh, wv)
        # prune: min piece costs
        for cz, mz in pz:
            if best and wcost + cz >= best[0]:
                break
            need = FULL & ~mz
            for cb, mb in pb:
                if best and wcost + cz + cb >= best[0]:
                    break
                if need & ~mb == 0:
                    tot = wcost + cz + cb
                    if not best or tot < best[0]:
                        best = (tot, wh, wv, cz, cb, mz, mb)
                        # record placement details
                        best_detail = (wh, wv, cz, cb)
print("best total piece+wall moves:", best[0] if best else None)
if best:
    tot, wh, wv, cz, cb, mz, mb = best
    print("walls: wh", wh, "(from", WH0, ") wv", wv, "(from", WV0, ")")
    # recover actual placements
    for name, piece, cost in (("Z", Z, cz), ("B", B, cb)):
        for dr in range(-min(p[0] for p in piece), 20 - max(p[0] for p in piece) + 1):
            for dc in range(-min(p[1] for p in piece), 20 - max(p[1] for p in piece) + 1):
                if abs(dr) + abs(dc) != cost:
                    continue
                cells = [(r + dr, c + dc) for (r, c) in piece]
                m = mask(images(cells, wh, wv))
                if (name == "Z" and m == mz) or (name == "B" and m == mb):
                    print(name, "dr", dr, "dc", dc)
                    break
            else:
                continue
            break
