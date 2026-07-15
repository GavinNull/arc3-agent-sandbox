import gridenv

f = gridenv.reset()
g = f.grids[-1]
for r,row in enumerate(g):
    line = ''.join(hex(v)[2:] if v<16 else '?' for v in row)
    print(f'{r:2d}', line)
