import json, sys
from pathlib import Path

def load(fp):
    content = Path(fp).read_text()
    idx = content.find("[")
    return json.loads(content[idx:])

r0, c0 = 52, 15
for fp in sys.argv[1:]:
    grid = load(fp)
    rows = []
    for r in range(r0, r0 + 5):
        row = [1 if grid[r][c] == 5 else 0 for c in range(c0, c0 + 5)]
        rows.append(row)
    print(fp)
    for row in rows:
        print("  " + "".join(str(x) for x in row))
