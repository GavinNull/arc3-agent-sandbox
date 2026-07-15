import json, sys
from pathlib import Path

def load(fp):
    content = Path(fp).read_text()
    idx = content.find("[")
    return json.loads(content[idx:])

grid = load(sys.argv[1])
row0 = int(sys.argv[2]) if len(sys.argv) > 2 else 52
cell_starts = [15, 22, 29, 36, 43]
for ci, c0 in enumerate(cell_starts):
    print(f"cell{ci+1} @col{c0}")
    for r in range(row0, row0 + 5):
        row = [1 if grid[r][c] == 5 else 0 for c in range(c0, c0 + 5)]
        print("  " + "".join(str(x) for x in row))
