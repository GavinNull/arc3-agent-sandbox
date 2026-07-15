import gridenv

def show(grid, label=""):
    print(f"--- {label} ---")
    # find bounding box of nonzero
    rows = [i for i,row in enumerate(grid) if any(c!=0 for c in row)]
    cols = [j for j in range(64) if any(grid[i][j]!=0 for i in range(64))]
    if rows:
        print("rows", min(rows), max(rows), "cols", min(cols), max(cols))
    vals = set()
    for row in grid:
        vals.update(row)
    print("values present:", sorted(vals))

f = gridenv.reset()
print("state", f.state, "levels_completed", f.levels_completed, "win_levels", f.win_levels)
print("available_actions", f.available_actions)
print("num grids", len(f.grids))
show(f.grids[-1], "initial")
