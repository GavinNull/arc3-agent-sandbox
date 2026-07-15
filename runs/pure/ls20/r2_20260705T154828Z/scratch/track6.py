import gridenv

def special(grid):
    cells = {}
    for r in range(64):
        for c in range(64):
            v = grid[r][c]
            if v not in (3,4,5):
                cells.setdefault(v, []).append((r,c))
    return cells

f = gridenv.reset()
seq = ["ACTION1"]*4 + ["ACTION3"]*3 + ["ACTION2"]*1
for act in seq:
    f = gridenv.step(act)
grid = f.grids[-1]
c = special(grid)
print(f.state, f.levels_completed, f.win_levels, f.action_count)
for k,v in c.items():
    print(k, v[:10], "..." if len(v)>10 else "")
