"""Level 5: search shape offset (sx,sy) + wall centers (cx,cy) so that
shape ∪ h-image ∪ v-image ∪ hv-image == main target exactly."""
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
s = set(shape); changed = True
while changed:
    changed = False
    for y in range(64):
        for x in range(63):
            if (x, y) not in s and (x-1,y) in s and (x+1,y) in s and (x,y-1) in s and (x,y+1) in s:
                s.add((x, y)); changed = True
shape = s
main = {c for c in target if not (15 <= c[1] <= 17) and not (9 <= c[0] <= 11 or (12 <= c[0] <= 14 and 39 <= c[1] <= 41))}

sx0 = min(c[0] for c in shape); sy0 = min(c[1] for c in shape)
base = [(x - sx0, y - sy0) for x, y in shape]

# candidate placements of the original shape inside main
cands = []
for dx in range(0, 45):
    for dy in range(0, 45):
        p = {(x + dx, y + dy) for x, y in base}
        if p <= main:
            cands.append((dx, dy, p))
print("candidate placements:", len(cands))

for dx, dy, p in cands:
    rest_needed = main - p
    for cx in range(0, 63):
        h = {(2 * cx - x, y) for x, y in p}
        for cy in range(0, 63):
            v = {(x, 2 * cy - y) for x, y in p}
            hv = {(2 * cx - x, 2 * cy - y) for x, y in p}
            u = p | h | v | hv
            if u == main:
                print("SOLUTION full4: shape at", dx, dy, "walls cx", cx, "cy", cy)
            # also try just 3 images subsets
    # try single-mirror unions
    for cx in range(0, 63):
        h = {(2 * cx - x, y) for x, y in p}
        if p | h == main:
            print("SOLUTION h: shape", dx, dy, "cx", cx)
    for cy in range(0, 63):
        v = {(x, 2 * cy - y) for x, y in p}
        if p | v == main:
            print("SOLUTION v: shape", dx, dy, "cy", cy)
print("done")
