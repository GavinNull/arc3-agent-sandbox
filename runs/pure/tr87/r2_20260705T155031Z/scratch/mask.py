import sys
sys.path.insert(0, r"C:\Users\12729\Desktop\arc3-bench\runs\pure\tr87\r2_20260705T155031Z")
import gridenv

def bracket_col(fr):
    g = fr.grids[-1]
    cols = [c for c in range(64) if g[48][c] == 0]
    return cols[0] if cols else None

def zone(fr, c0):
    g = fr.grids[-1]
    return tuple(tuple(g[r][c0:c0+5]) for r in range(52, 57))

def mask(pat, bg):
    return tuple(tuple(1 if v != bg else 0 for v in row) for row in pat)

def icon(grid, r0, c0):
    return tuple(tuple(grid[r][c0+1:c0+6]) for r in range(r0+1, r0+6))

f = gridenv.reset()
grid = f.grids[-1]
groups = [4, 13, 22]
icons = []
labels = []
for gi, g in enumerate(groups):
    icons.append((mask(icon(grid, g, 12), 10), f"g{gi}L10"));
    icons.append((mask(icon(grid, g, 22), 7), f"g{gi}L7"))
    icons.append((mask(icon(grid, g, 35), 10), f"g{gi}R10"))
    icons.append((mask(icon(grid, g, 45), 7), f"g{gi}R7"))

zone_cols = [15, 22, 29, 36, 43]
for c0 in zone_cols:
    while bracket_col(f) != c0:
        f = gridenv.step('ACTION4')
    states = [zone(f, c0)]
    for i in range(6):
        f = gridenv.step('ACTION1')
        states.append(zone(f, c0))
    msk_states = [mask(s, 7) for s in states]
    matches = []
    for rot, m in enumerate(msk_states):
        for mm, lab in icons:
            if m == mm:
                matches.append((rot, lab))
    print(c0, matches)
