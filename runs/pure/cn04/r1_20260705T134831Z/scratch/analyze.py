"""Parse the last grid in out.json into shapes.

Shapes: connected components of non-background colors. Tabs (color 8) are
attached to the adjacent body color. Prints per-shape: color, body block
top-left pixel coords, tab blocks with attach direction.
"""
import json
import sys
from collections import deque
from pathlib import Path

SC = Path(__file__).resolve().parent
HEX = "0123456789abcdef"


def load():
    out = json.loads((SC / "out.json").read_text(encoding="utf-8"))
    for r in reversed(out["results"]):
        if "grid" in r:
            return r
    raise SystemExit("no grid in out.json")


def main():
    r = load()
    g = [[HEX.index(ch) for ch in row] for row in r["grid"]]
    # background = most common color
    from collections import Counter
    cnt = Counter(v for row in g for v in row)
    bg = cnt.most_common(1)[0][0]
    # bar row 0: ignore colors 4 and whatever on row 0
    seen = [[False] * 64 for _ in range(64)]
    comps = []
    for i in range(1, 64):
        for j in range(64):
            if g[i][j] != bg and not seen[i][j]:
                q = deque([(i, j)])
                seen[i][j] = True
                cells = []
                while q:
                    a, b = q.popleft()
                    cells.append((a, b))
                    for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        na, nb = a + da, b + db
                        if 0 < na < 64 and 0 <= nb < 64 and not seen[na][nb] and g[na][nb] != bg:
                            seen[na][nb] = True
                            q.append((na, nb))
                comps.append(cells)
    for cells in comps:
        colors = Counter(g[a][b] for a, b in cells)
        body = sorted((a, b) for a, b in cells if g[a][b] != 8)
        tabs = sorted((a, b) for a, b in cells if g[a][b] == 8)
        bodyblocks = sorted(set((a - a % 3 + (min(x for x, y in body) % 3), b - b % 3 + (min(y for x, y in body) % 3)) for a, b in body))
        # simpler: block top-left = cells where both offsets align with min
        r0 = min(a for a, b in body)
        c0 = min(b for a, b in body)
        bb = sorted(set(((a - r0) // 3, (b - c0) // 3) for a, b in body))
        tb = sorted(set(((a - r0) // 3, (b - c0) // 3) for a, b in tabs))
        main_color = [c for c in colors if c != 8][0]
        print(json.dumps({
            "color": main_color, "origin": [r0, c0],
            "body_blocks": bb, "tab_blocks": tb,
            "n_body": len(body), "n_tab": len(tabs),
        }))


if __name__ == "__main__":
    main()
