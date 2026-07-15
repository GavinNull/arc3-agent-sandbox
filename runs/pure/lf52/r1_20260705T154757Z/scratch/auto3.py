import gridenv

def clusters(grid, val):
    pts = set((i,j) for i in range(64) for j in range(64) if grid[i][j]==val)
    seen=set(); groups=[]
    for p in list(pts):
        if p in seen: continue
        stack=[p]; comp=[]
        while stack:
            c=stack.pop()
            if c in seen: continue
            seen.add(c); comp.append(c)
            for dx in (-1,0,1):
                for dy in (-1,0,1):
                    n=(c[0]+dx,c[1]+dy)
                    if n in pts and n not in seen:
                        stack.append(n)
        groups.append(comp)
    groups.sort(key=lambda comp: (min(p[0] for p in comp), min(p[1] for p in comp)))
    return groups

def center(comp):
    rs=[p[0] for p in comp]; cs=[p[1] for p in comp]
    return (sum(rs)//len(rs), sum(cs)//len(cs))

f = gridenv.reset()
grid = f.grids[-1]
total=0
MAXSTEPS=1400
last_lvl = f.levels_completed
for step_i in range(MAXSTEPS):
    if f.state != "NOT_FINISHED":
        print("FINISHED", f.state, f.levels_completed, "total", total)
        break
    if f.levels_completed != last_lvl:
        print("advanced to level", f.levels_completed, "after", total, "actions")
        last_lvl = f.levels_completed
    egroups = clusters(grid, 14)
    tgroups = clusters(grid, 2)
    if tgroups:
        cy,cx = center(tgroups[0])
        f = gridenv.step("ACTION6", x=cx, y=cy)
        grid = f.grids[-1]
        total+=1
        continue
    if not egroups:
        print("no E left at step", step_i, "state", f.state, "lvl", f.levels_completed)
        break
    moved=False
    for eg in egroups:
        cy,cx = center(eg)
        f2 = gridenv.step("ACTION6", x=cx, y=cy)
        total+=1
        g2 = f2.grids[-1]
        if clusters(g2,2):
            f = f2; grid=g2; moved=True
            break
        else:
            f = f2; grid=g2
    if not moved:
        print("stuck at step", step_i, "E clusters", len(egroups), "lvl", f.levels_completed)
        break

print("DONE total actions this script", total, "state", f.state, "lvl", f.levels_completed, "win_levels", f.win_levels, "action_count", f.action_count)
