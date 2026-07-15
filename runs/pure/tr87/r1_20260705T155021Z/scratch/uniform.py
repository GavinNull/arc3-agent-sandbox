import sys
sys.path.insert(0, r"C:\Users\12729\Desktop\arc3-bench\runs\pure\tr87\r1_20260705T155021Z")
import gridenv

def bracket_col(fr):
    g = fr.grids[-1]
    cols = [c for c in range(64) if g[48][c] == 0]
    return cols[0] if cols else None

def zone(fr, c0):
    g = fr.grids[-1]
    return tuple(tuple(g[r][c0:c0+5]) for r in range(52, 57))

zone_cols = [15, 22, 29, 36, 43]

f = gridenv.reset()
allstates = {}
for c0 in zone_cols:
    while bracket_col(f) != c0:
        f = gridenv.step('ACTION4')
    states = [zone(f, c0)]
    for i in range(6):
        f = gridenv.step('ACTION1')
        states.append(zone(f, c0))
    allstates[c0] = states

target = allstates[15][0]
print("target shape (zone15 rot0):", target)
for c0 in zone_cols:
    matches = [i for i,s in enumerate(allstates[c0]) if s == target]
    print(c0, "match rotations:", matches)
