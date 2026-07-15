import sys
sys.path.insert(0, r"C:\Users\12729\Desktop\arc3-bench\runs\pure\tr87\r1_20260705T155021Z")
import gridenv

f = gridenv.reset()
grid = f.grids[-1]

def icon(r0, c0):
    return tuple(tuple(grid[r][c0+1:c0+6]) for r in range(r0+1, r0+6))

groups = [4, 13, 22]
icons_7 = []
labels = []
for gi,g in enumerate(groups):
    icons_7.append(icon(g, 22)); labels.append(f"g{gi}L")
    icons_7.append(icon(g, 45)); labels.append(f"g{gi}R")

def zone(fr, c0):
    g = fr.grids[-1]
    return tuple(tuple(g[r][c0:c0+5]) for r in range(52, 57))

def bracket_col(fr):
    g = fr.grids[-1]
    cols = [c for c in range(64) if g[48][c] == 0]
    return cols[0] if cols else None

zone_cols = [15, 22, 29, 36, 43]

for c0 in zone_cols:
    while bracket_col(f) != c0:
        f = gridenv.step('ACTION4')
    states = [zone(f, c0)]
    for i in range(6):
        f = gridenv.step('ACTION1')
        states.append(zone(f, c0))
    matches = []
    for rot, s in enumerate(states):
        for j, ic in enumerate(icons_7):
            if s == ic:
                matches.append((rot, labels[j]))
    print("col", c0, "matches", matches)
