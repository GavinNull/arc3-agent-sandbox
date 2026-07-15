import json, sys
from pathlib import Path

fp = Path(sys.argv[1])
content = fp.read_text()
idx = content.find("[")
grid = json.loads(content[idx:])

r0, r1 = 39, 58
c0, c1 = 14, 50
for r in range(r0, r1):
    row = grid[r][c0:c1]
    print(r, " ".join(f"{x:2d}" for x in row))
