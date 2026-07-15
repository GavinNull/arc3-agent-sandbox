import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
lines = (HERE / "grid0.txt").read_text().splitlines()
grid = [[int(v) for v in l.split()] for l in lines]
R = len(grid)
C = len(grid[0])


def is_wall(r, c, wallcolor):
    if r < 0 or r >= R or c < 0 or c >= C:
        return True
    v = grid[r][c]
    return v == wallcolor


def render(cmin, cmax, wallcolor):
    for r in range(R):
        row = ""
        for c in range(cmin, cmax):
            v = grid[r][c]
            if v == wallcolor:
                row += "#"
            elif v == 10:
                row += "B"
            else:
                row += "."
        print(f"{r:2d} " + row)


print("LEFT MAZE (cols0-31, wall=11)")
render(0, 32, 11)
print()
print("RIGHT MAZE (cols32-63, wall=12)")
render(32, 64, 12)
