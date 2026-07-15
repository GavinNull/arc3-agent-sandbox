import ast
from pathlib import Path
from collections import Counter

def load_grid(path):
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    i = text.find("[")
    return ast.literal_eval(text[i:])

grid = load_grid("scratch/frame5.txt")
h = len(grid)
w = len(grid[0])
counts = Counter()
for r in grid:
    counts.update(r)
print("color counts:", counts)

# print left half (cols 0-33) and right half (cols 32-63) color-5 open mask compactly
def colmask(c0, c1):
    lines = []
    for r in range(h):
        line = "".join("." if grid[r][c] == 5 else ("#" if grid[r][c] in (11,12) else str(grid[r][c])[0]) for c in range(c0, c1))
        lines.append(line)
    return "\n".join(lines)

print("LEFT (0-33):")
print(colmask(0, 34))
print("RIGHT (30-64):")
print(colmask(30, 64))
