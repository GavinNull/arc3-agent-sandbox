import gridenv

def dump(grid):
    chars = "0123456789ABCDEF"
    return ["".join(chars[c] for c in row) for row in grid]

f = gridenv.reset()
f2 = gridenv.step("ACTION6", x=21, y=20)
for row in dump(f2.grids[-1])[9:32]:
    print(row)
