import json, sys
from collections import Counter
from pathlib import Path

def load(f):
    return json.loads(Path(f).read_text())

def coarse(g):
    rows = []
    for r in range(4, 60, 5):
        row = []
        for c in range(4, 60, 5):
            v = Counter(g[i][j] for i in range(r, r+5) for j in range(c, c+5)).most_common(1)[0][0]
            row.append(v)
        rows.append(row)
    return rows

def show(rows):
    sym = {5:'#', 10:'@', 11:'.', 12:'.'}
    for i, row in enumerate(rows):
        print(f"{i:2d} " + ''.join(sym.get(v, str(v)[-1]) for v in row))

if __name__ == '__main__':
    show(coarse(load(sys.argv[1])))
