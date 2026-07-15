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
print("reset", special(f.grids[-1]))
for i in range(10):
    f = gridenv.step("ACTION1")
    print(i, "A1", special(f.grids[-1]))
