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

def dump(grid):
    chars="0123456789ABCDEF"
    return ["".join(chars[c] for c in row) for row in grid]

f = gridenv.reset()
grid = f.grids[-1]
total=0
last_lvl = f.levels_completed
while f.state=="NOT_FINISHED" and f.levels_completed==0 and total<50:
    egroups = clusters(grid,14); tgroups=clusters(grid,2)
    if tgroups:
        cy,cx=center(tgroups[0]); f=gridenv.step("ACTION6",x=cx,y=cy)
    elif egroups:
        cy,cx=center(egroups[0]); f=gridenv.step("ACTION6",x=cx,y=cy)
    else:
        break
    grid=f.grids[-1]; total+=1

print("level0 done in", total, "actions, state", f.state, "lvl", f.levels_completed)
for row in dump(grid):
    print(row)
