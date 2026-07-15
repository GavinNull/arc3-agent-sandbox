"""Level 5: search (dx,dy,cx,cy) with union of images covering all visible b,
extra cells allowed only under current wall bands (cols 9-11 or rows 15-17)."""
import json
from itertools import product
from pathlib import Path
g = json.loads((Path(__file__).parent / "last_grid.json").read_text())

shape = set(); vis = set()
for y in range(64):
    for x in range(63):
        c = g[y][x]
        if c == '5' and y < 63:
            shape.add((x, y))
        elif c == 'b':
            vis.add((x, y))
s = set(shape); changed = True
while changed:
    changed = False
    for y in range(64):
        for x in range(63):
            if (x, y) not in s and (x-1,y) in s and (x+1,y) in s and (x,y-1) in s and (x,y+1) in s:
                s.add((x, y)); changed = True
shape = s
sx0 = min(c[0] for c in shape); sy0 = min(c[1] for c in shape)
base = [(x - sx0, y - sy0) for x, y in shape]
W = max(c[0] for c in base); H = max(c[1] for c in base)
print("shape", len(base), "bbox", W, H, "visible b", len(vis))

def wallok(c):
    return 9 <= c[0] <= 11 or 15 <= c[1] <= 17

sols = []
for dx, dy in product(range(0, 63 - W), range(0, 64 - H)):
    p = frozenset((x + dx, y + dy) for x, y in base)
    for cx in range(3, 60):
        h = {(2 * cx - x, y) for x, y in p}
        if min(x for x, _ in h) < 0 or max(x for x, _ in h) > 62:
            continue
        for cy in range(3, 60):
            v = {(x, 2 * cy - y) for x, y in p}
            if min(y for _, y in v) < 0 or max(y for _, y in v) > 62:
                continue
            hv = {(2 * cx - x, 2 * cy - y) for x, y in p}
            for u, tag in ((p | h | v | hv, "4"), (p | h | v, "3")):
                if vis <= u and all(c in vis or wallok(c) for c in u):
                    sols.append((tag, dx, dy, cx, cy))
                    print("SOL", tag, "shape offset", dx, dy, "cx", cx, "cy", cy)
print("done", len(sols))
