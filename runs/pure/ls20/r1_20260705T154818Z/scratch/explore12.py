import gridenv

f = gridenv.reset()
g = f.grids[-1]
def printbox(g, r0,r1,c0,c1):
    for r in range(r0,r1):
        print(r, ''.join(str(v) for v in g[r][c0:c1]))

print('TOP BOX rows8-17 cols32-43')
printbox(g, 8,17,32,43)
print('BOTTOM LEFT BOX rows52-61 cols3-14')
printbox(g, 52,61,3,14)
print('marker/target box rows44-50 cols33-40')
printbox(g, 44,50,33,40)

# try clicking a cell in bottom-left box
f = gridenv.step('ACTION6', x=7, y=55)
print('after click state', f.state)
g2 = f.grids[-1]
printbox(g2, 52,61,3,14)
