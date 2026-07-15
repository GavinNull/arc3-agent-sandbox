import gridenv

def dump(grid):
    chars = "0123456789ABCDEF"
    return ["".join(chars[c] for c in row) for row in grid]

f = gridenv.reset()
base = dump(f.grids[-1])

clicks = [(19,19),(19,25),(24,25)]  # x,y within group1, group2 (approx), group4
for (x,y) in clicks:
    f2 = gridenv.step("ACTION6", x=x, y=y)
    g2 = dump(f2.grids[-1])
    diffs = [(i,j,base[i][j],g2[i][j]) for i in range(64) for j in range(64) if base[i][j]!=g2[i][j]]
    print("click", (x,y), "state", f2.state, "n diffs", len(diffs))
    base = g2

for row in base[9:44]:
    print(row)
