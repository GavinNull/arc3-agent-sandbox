import gridenv

def special(grid):
    cells = {}
    for r in range(64):
        for c in range(64):
            v = grid[r][c]
            if v not in (3,4,5):
                cells.setdefault(v, []).append((r,c))
    return cells

def block_center(cells, val):
    pts = cells.get(val, [])
    if not pts: return None
    rs = [p[0] for p in pts]; cs = [p[1] for p in pts]
    return (min(rs),max(rs),min(cs),max(cs))

f = gridenv.reset()
c = special(f.grids[-1])
print("reset 12block", block_center(c,12), "state", f.state, f.levels_completed)
for act in ["ACTION3","ACTION3","ACTION3","ACTION4","ACTION4","ACTION4","ACTION4","ACTION4"]:
    f = gridenv.step(act)
    c = special(f.grids[-1])
    print(act, "12block", block_center(c,12), "state", f.state, f.levels_completed, f.action_count)
