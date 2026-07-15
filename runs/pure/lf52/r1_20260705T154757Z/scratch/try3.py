import gridenv

def dump(grid):
    chars = "0123456789ABCDEF"
    return ["".join(chars[c] for c in row) for row in grid]

f = gridenv.reset()
base = dump(f.grids[-1])

# click on an E cell, e.g row19 col21 (0-indexed row,col) - EEEE cluster around row18-21,col19-22
pts = [(20,21),(12,13),(30,12),(9,9),(0,0)]
for (y,x) in pts:
    f2 = gridenv.step("ACTION6", x=x, y=y)
    g2 = dump(f2.grids[-1])
    diffs = [(i,j,base[i][j],g2[i][j]) for i in range(64) for j in range(64) if base[i][j]!=g2[i][j]]
    print("click", (x,y), "diffs", len(diffs), diffs[:30], "state", f2.state)
    base = g2
