import ast
from pathlib import Path

def load_grid(path):
    text = Path(path).read_text(encoding="utf-8")
    i = text.find("[")
    return ast.literal_eval(text[i:])

grid = load_grid("scratch/frame15.txt")

for (r, c, label) in [(49, 19, "obj3 orig"), (49, 39, "obj4 orig")]:
    print(label, [grid[rr][c:c+5] for rr in range(r, r+5)])
