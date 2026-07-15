import gridenv

def cellval(g,r,c):
    return g[r][c]

f = gridenv.reset()
f = gridenv.step("ACTION6", x=25, y=49)
print('nframes', len(f.grids))
for i,g in enumerate(f.grids):
    print(i, g[49][24], g[49][25], g[50][25], g[0][62])
