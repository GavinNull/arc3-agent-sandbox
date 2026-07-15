import gridenv, json, sys

def show(grid, label=""):
    print("---", label)
    # find bounding box of non-zero
    rows=[r for r in range(64) if any(c!=0 for c in grid[r])]
    if not rows:
        print("empty")
        return
    r0,r1=min(rows),max(rows)
    cols=[c for c in range(64) if any(grid[r][c]!=0 for r in range(64))]
    c0,c1=min(cols),max(cols)
    print(f"bbox rows {r0}-{r1} cols {c0}-{c1}")
    for r in range(r0,r1+1):
        print("".join(str(grid[r][c]) if grid[r][c]!=0 else "." for c in range(c0,c1+1)))

f = gridenv.reset()
print("state", f.state, "avail", f.available_actions, "levels", f.levels_completed, f.win_levels, "actions", f.action_count)
show(f.grids[-1], "initial")
