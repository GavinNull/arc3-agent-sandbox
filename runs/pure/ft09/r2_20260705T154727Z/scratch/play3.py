import gridenv

def flashdiff(g0,g1):
    cells=[(r,c,g0[r][c],g1[r][c]) for r in range(64) for c in range(64) if g0[r][c]!=g1[r][c]]
    if not cells:
        return "none"
    rs=[c[0] for c in cells]; cs=[c[1] for c in cells]
    return f"n={len(cells)} rows={min(rs)}-{max(rs)} cols={min(cs)}-{max(cs)}"

pts = [(15,12),(45,45),(3,3),(50,20),(20,50),(10,40),(40,10)]
f = gridenv.reset()
prev_final = f.grids[-1]
for x,y in pts:
    f = gridenv.step('ACTION6', x=x, y=y)
    gs = f.grids
    print(x,y,"nframes",len(gs), flashdiff(prev_final, gs[0]) if len(gs)>1 else "-", "final==prev:", prev_final==gs[-1])
    prev_final = gs[-1]
