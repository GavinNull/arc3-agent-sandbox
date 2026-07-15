import ast
from pathlib import Path

def load_grid(path):
    text = Path(path).read_text(encoding="utf-8")
    i = text.find("[")
    return ast.literal_eval(text[i:])

grid = load_grid("scratch/frame15.txt")
H = len(grid)
W = len(grid[0])

def char(r, c):
    v = grid[r][c]
    if v == 5:
        return "."
    if v in (11, 12):
        return "#"
    if v == 10:
        return "@"
    if v == 0:
        return "0"
    return "?"

for r in range(H):
    print(f"{r:2d} " + "".join(char(r, c) for c in range(W)))
