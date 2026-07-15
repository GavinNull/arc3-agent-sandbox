import json, sys
from pathlib import Path

def load(fp):
    content = Path(fp).read_text()
    idx = content.find("[")
    return json.loads(content[idx:])

grid = load(sys.argv[1])
r0, r1 = 46, 64
c0, c1 = 10, 50
for r in range(r0, r1):
    row = grid[r][c0:c1]
    print(r, " ".join(f"{x:2d}" for x in row))
