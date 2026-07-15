import gridenv

def dump(grid):
    chars = "0123456789ABCDEF"
    return ["".join(chars[c] for c in row) for row in grid]

f = gridenv.reset()
base = dump(f.grids[-1])

for act in ["ACTION1","ACTION2","ACTION3","ACTION4"]:
    f2 = gridenv.step(act)
    g2 = dump(f2.grids[-1])
    diffs = [(i,j,base[i][j],g2[i][j]) for i in range(64) for j in range(64) if base[i][j]!=g2[i][j]]
    print(act, "state", f2.state, "diffs", len(diffs), diffs[:20])
    base = g2
