import gridenv

def find_vals(g, vals):
    pts=[]
    for r in range(64):
        for c in range(64):
            if g[r][c] in vals:
                pts.append((r,c))
    return pts

def bbox(pts):
    if not pts: return None
    rs=[p[0] for p in pts]; cs=[p[1] for p in pts]
    return (min(rs),max(rs),min(cs),max(cs))

f = gridenv.reset()
g0 = f.grids[-1]
print('init blob bbox', bbox(find_vals(g0,{9,10})))
print('init state', f.state, f.available_actions)

seq = ["ACTION3"]*5 + ["ACTION4"]*10 + ["ACTION2"]*5 + ["ACTION1"]*5
for act in seq:
    f = gridenv.step(act)
    g = f.grids[-1]
    bb = bbox(find_vals(g,{9,10}))
    print(act, 'state', f.state, 'blobbbox', bb, 'avail', f.available_actions)
    if f.state != 'NOT_FINISHED':
        break
