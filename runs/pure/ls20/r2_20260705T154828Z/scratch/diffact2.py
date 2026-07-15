import gridenv, sys

f = gridenv.reset()
prev = f.grids[-1]
acts = [("ACTION1",None,None),("ACTION1",None,None),("ACTION1",None,None),("ACTION3",None,None),("ACTION3",None,None),("ACTION3",None,None)]
for a,x,y in acts:
    if x is not None:
        f = gridenv.step(a, x=x, y=y)
    else:
        f = gridenv.step(a)
    cur = f.grids[-1]
    diffs = []
    for r in range(64):
        for c in range(64):
            if prev[r][c] != cur[r][c]:
                diffs.append((r,c,prev[r][c],cur[r][c]))
    print(a, "diffs:", len(diffs))
    prev = cur
print(f.state, f.levels_completed, f.action_count, f.available_actions)
