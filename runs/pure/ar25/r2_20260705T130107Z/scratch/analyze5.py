"""Analyze level 5: find translations/flips mapping shape onto target."""
import json
from pathlib import Path
g = json.loads((Path(__file__).parent / "last_grid.json").read_text())

shape = set(); target = set()
for y in range(64):
    for x in range(63):
        c = g[y][x]
        if c == '5' and y < 63:
            shape.add((x, y))
        elif c == 'b':
            target.add((x, y))
# include dot holes inside shape (9 cells surrounded by 5s): normalize by filling
# shape dots: pattern '595' - treat 9 fully inside bbox rows as part; simpler: fill holes
def fill(cells):
    s = set(cells)
    add = set()
    for (x, y) in list(s):
        pass
    # fill any 9-cell whose 4 neighbors include >=3 shape cells? use bbox row segments
    return s
print("shape cells", len(shape), "target", len(target))
# separate target into wall-gap cells (rows 15-17 or cols 12-14) vs main
main = {c for c in target if not (15 <= c[1] <= 17) and not (9 <= c[0] <= 11 or (12 <= c[0] <= 14 and 39 <= c[1] <= 41))}
gaps = target - main
print("main", len(main), "gaps", len(gaps), "gap cells sample", sorted(gaps)[:6])

def norm(cells):
    mx = min(c[0] for c in cells); my = min(c[1] for c in cells)
    return frozenset((x - mx, y - my) for x, y in cells), (mx, my)

def hflip(cells):
    M = max(c[0] for c in cells)
    return {(M - x, y) for x, y in cells}
def vflip(cells):
    M = max(c[1] for c in cells)
    return {(x, M - y) for x, y in cells}

# fill shape dot holes: any (x,y) with left&right in shape or up&down in shape
s = set(shape)
changed = True
while changed:
    changed = False
    for y in range(64):
        for x in range(63):
            if (x, y) not in s and ((x-1,y) in s and (x+1,y) in s) and ((x,y-1) in s and (x,y+1) in s):
                s.add((x, y)); changed = True
shape = s
print("shape filled", len(shape))

variants = {"id": shape, "h": hflip(shape), "v": vflip(shape), "hv": hflip(vflip(shape))}
# try pairs of variants and translations to tile `main` (allow overlap)
mainN, moff = norm(main)
found = []
for n1, v1 in variants.items():
    s1, o1 = norm(v1)
    for n2, v2 in variants.items():
        s2, o2 = norm(v2)
        # anchor s1 at every offset, s2 fills the rest
        W = 40; H = 40
        for dx1 in range(-5, 30):
            for dy1 in range(-5, 30):
                a = {(x + dx1, y + dy1) for x, y in s1}
                if not a <= mainN:
                    continue
                rest = mainN - a
                # find offset for s2 covering rest
                for dx2 in range(-5, 30):
                    for dy2 in range(-5, 30):
                        b = {(x + dx2, y + dy2) for x, y in s2}
                        if rest <= b and b <= mainN:
                            found.append((n1, dx1, dy1, n2, dx2, dy2))
print("main offset", moff)
for f in found[:10]:
    print(f)
