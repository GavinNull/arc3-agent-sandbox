import gridenv

def special(grid):
    cells = {}
    for r in range(64):
        for c in range(64):
            v = grid[r][c]
            if v not in (3,4,5):
                cells.setdefault(v, []).append((r,c))
    return cells

def bbox(cells, val):
    pts = cells.get(val, [])
    if not pts: return None
    rs = [p[0] for p in pts]; cs = [p[1] for p in pts]
    return (min(rs),max(rs),min(cs),max(cs))

f = gridenv.reset()
seq = ["ACTION1"]*4 + ["ACTION3"]*3 + ["ACTION2"]*1
seq += ["ACTION4"]*3 + ["ACTION1"]*3
seq += ["ACTION4"]*2 + ["ACTION1"]*3
for act in seq:
    f = gridenv.step(act)
    c = special(f.grids[-1])
    print(act, "12box", bbox(c,12), "9box", c.get(9,[])[:8], "state", f.state, f.levels_completed, f.win_levels, f.action_count)
