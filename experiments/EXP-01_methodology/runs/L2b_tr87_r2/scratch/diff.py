import json, sys
from pathlib import Path

def load(h):
    return json.load(open(Path(__file__).parent/'states'/f'{h}.json'))

def diff(h1, h2):
    g1, g2 = load(h1), load(h2)
    cells = []
    for r in range(len(g1)):
        for c in range(len(g1[0])):
            if g1[r][c] != g2[r][c]:
                cells.append((r, c, g1[r][c], g2[r][c]))
    return cells

if __name__ == '__main__':
    h1, h2 = sys.argv[1], sys.argv[2]
    cells = diff(h1, h2)
    print(len(cells), 'cells differ')
    rows = sorted(set(c[0] for c in cells))
    cols = sorted(set(c[1] for c in cells))
    if rows:
        print('row range', rows[0], rows[-1], 'col range', cols[0], cols[-1])
    for cell in cells[:60]:
        print(cell)
