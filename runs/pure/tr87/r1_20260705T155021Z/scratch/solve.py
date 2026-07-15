import sys
sys.path.insert(0, r"C:\Users\12729\Desktop\arc3-bench\runs\pure\tr87\r1_20260705T155021Z")
import gridenv

f = gridenv.reset()
grid = f.grids[-1]

def icon(r0, c0):
    return tuple(tuple(grid[r][c0+1:c0+6]) for r in range(r0+1, r0+6))

groups = [4, 13, 22]
icons_7 = []
for g in groups:
    icons_7.append(icon(g, 22))
    icons_7.append(icon(g, 45))

def zone(fr, c0):
    g = fr.grids[-1]
    return tuple(tuple(g[r][c0:c0+5]) for r in range(52, 57))

zone_cols = [15, 22, 29, 36, 43]

# figure current bracket position
def bracket_col(fr):
    g = fr.grids[-1]
    cols = [c for c in range(64) if g[48][c] == 0]
    return cols[0] if cols else None

print("bracket start", bracket_col(f))

targets = icons_7[:5]  # zone i -> icons_7[i]

for zi, c0 in enumerate(zone_cols):
    # move bracket to c0 using ACTION4 (forward order 15->22->29->36->43)
    while bracket_col(f) != c0:
        f = gridenv.step('ACTION4')
    target = targets[zi]
    cur = zone(f, c0)
    rot = 0
    while cur != target and rot < 8:
        f = gridenv.step('ACTION1')
        cur = zone(f, c0)
        rot += 1
    print(f"zone {zi} col{c0}: matched={cur==target} rot={rot} lvl={f.levels_completed} state={f.state}")
    if f.state != "NOT_FINISHED":
        break

print("FINAL", f.state, f.levels_completed, f.win_levels, f.action_count)
