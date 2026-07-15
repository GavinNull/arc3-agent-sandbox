import gridenv, sys

f = gridenv.reset()
grid = f.grids[-1]
chars = "0123456789ABCDEF"
for row in grid:
    print("".join(chars[c] for c in row))
