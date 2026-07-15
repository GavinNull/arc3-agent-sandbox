"""Print bounding boxes of each color in last_grid.json (excluding counter col 63)."""
import json
from pathlib import Path
g = json.loads((Path(__file__).parent / "last_grid.json").read_text())
boxes = {}
for y in range(64):
    for x in range(63):
        c = g[y][x]
        if c == '9':
            continue
        b = boxes.setdefault(c, [x, y, x, y, 0])
        b[0] = min(b[0], x); b[1] = min(b[1], y)
        b[2] = max(b[2], x); b[3] = max(b[3], y); b[4] += 1
for c, b in sorted(boxes.items()):
    print(f"color {c}: x {b[0]}..{b[2]}  y {b[1]}..{b[3]}  cells {b[4]}")
