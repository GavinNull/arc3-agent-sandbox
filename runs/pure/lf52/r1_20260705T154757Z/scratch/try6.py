import gridenv

def dump(grid):
    chars = "0123456789ABCDEF"
    return ["".join(chars[c] for c in row) for row in grid]

f = gridenv.reset()
base = dump(f.grids[-1])

f2 = gridenv.step("ACTION6", x=21, y=20)
base = dump(f2.grids[-1])

# click on the '2' cell around row19-20 col29-32
f3 = gridenv.step("ACTION6", x=30, y=19)
g3 = dump(f3.grids[-1])
diffs = [(i,j,base[i][j],g3[i][j]) for i in range(64) for j in range(64) if base[i][j]!=g3[i][j]]
print("state", f3.state, "levels_completed", f3.levels_completed, "diffs", len(diffs))
for row in g3[9:32]:
    print(row)
