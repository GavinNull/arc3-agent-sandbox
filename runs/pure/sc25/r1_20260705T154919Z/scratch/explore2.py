import gridenv

def show(g, r0=0, r1=64, c0=0, c1=64):
    for r in range(r0, r1):
        print(r, ' '.join(f'{g[r][c]:2d}' for c in range(c0, c1)))

def find_vals(g, vals):
    pts=[]
    for r in range(64):
        for c in range(64):
            if g[r][c] in vals:
                pts.append((r,c,g[r][c]))
    return pts

f = gridenv.reset()
g0 = f.grids[-1]
print('avail', f.available_actions)
pts = find_vals(g0, {9,10})
print('blob pts', pts)
rs = [p[0] for p in pts]; cs=[p[1] for p in pts]
print('bbox', min(rs), max(rs), min(cs), max(cs))
