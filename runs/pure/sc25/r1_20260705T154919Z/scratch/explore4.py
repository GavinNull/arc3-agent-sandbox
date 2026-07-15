import gridenv

def show(g, r0=0, r1=64, c0=0, c1=64):
    for r in range(r0, r1):
        print(r, ' '.join(f'{g[r][c]:2d}' for c in range(c0, c1)))

f = gridenv.reset()
g0 = f.grids[-1]
print("=== initial bottom ===")
show(g0, 44, 64, 0, 64)
