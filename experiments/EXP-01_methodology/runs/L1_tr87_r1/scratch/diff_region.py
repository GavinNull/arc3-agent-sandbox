import json, sys
from pathlib import Path

def load(fp):
    content = Path(fp).read_text()
    idx = content.find("[")
    return json.loads(content[idx:])

r0, r1 = 51, 58
c0, c1 = 14, 50

prev = load(sys.argv[1])
for fp in sys.argv[2:]:
    cur = load(fp)
    diffs = []
    for r in range(r0, r1):
        for c in range(c0, c1):
            if prev[r][c] != cur[r][c]:
                diffs.append((r, c, prev[r][c], cur[r][c]))
    print(fp, "ndiff=", len(diffs), diffs)
    prev = cur
