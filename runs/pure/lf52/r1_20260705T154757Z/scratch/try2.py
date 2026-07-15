import gridenv

def dump(grid):
    chars = "0123456789ABCDEF"
    return ["".join(chars[c] for c in row) for row in grid]

f = gridenv.reset()
base = dump(f.grids[-1])
print("avail", f.available_actions)

f2 = gridenv.step("ACTION7")
g2 = dump(f2.grids[-1])
diffs = [(i,j,base[i][j],g2[i][j]) for i in range(64) for j in range(64) if base[i][j]!=g2[i][j]]
print("ACTION7 diffs", len(diffs), diffs[:20], "state", f2.state)
