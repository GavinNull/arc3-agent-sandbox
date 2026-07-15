import gridenv

def dump(grid):
    return grid

def clusters(grid, val):
    pts = [(i,j) for i in range(64) for j in range(64) if grid[i][j]==val]
    # group into clusters by proximity
    pts = set(pts)
    seen = set()
    groups = []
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
    return groups

def center(comp):
    rs=[p[0] for p in comp]; cs=[p[1] for p in comp]
    return (sum(rs)//len(rs), sum(cs)//len(cs))

f = gridenv.reset()
grid = f.grids[-1]

for step_i in range(40):
    egroups = clusters(grid, 14)
    tgroups = clusters(grid, 2)
    print(f"step {step_i}: E clusters={len(egroups)} target clusters={len(tgroups)} state={f.state} lvl={f.levels_completed}")
    if f.state != "NOT_FINISHED":
        break
    if tgroups:
        # a target already showing, click it to complete move
        cy,cx = center(tgroups[0])
        f = gridenv.step("ACTION6", x=cx, y=cy)
    elif egroups:
        cy,cx = center(egroups[0])
        f = gridenv.step("ACTION6", x=cx, y=cy)
    else:
        print("no clusters found, stopping")
        break
    grid = f.grids[-1]

print("final state", f.state, f.levels_completed, f.win_levels, f.action_count)
