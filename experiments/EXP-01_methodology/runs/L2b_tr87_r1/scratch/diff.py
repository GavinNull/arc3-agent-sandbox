"""Simple grid diff tool: report changed cells and bounding boxes of change."""
from __future__ import annotations


def diff_grids(a, b):
    changes = []
    for r in range(len(a)):
        for c in range(len(a[0])):
            if a[r][c] != b[r][c]:
                changes.append((r, c, a[r][c], b[r][c]))
    return changes


def summarize(a, b):
    changes = diff_grids(a, b)
    if not changes:
        return "no change"
    rows = [r for r, c, o, n in changes]
    cols = [c for r, c, o, n in changes]
    from collections import Counter
    val_pairs = Counter((o, n) for r, c, o, n in changes)
    return {
        "n_changed": len(changes),
        "row_range": (min(rows), max(rows)),
        "col_range": (min(cols), max(cols)),
        "value_transitions": val_pairs.most_common(10),
    }


def print_grid(g, r0=0, r1=None, c0=0, c1=None):
    r1 = len(g) if r1 is None else r1
    c1 = len(g[0]) if c1 is None else c1
    for row in g[r0:r1]:
        print(''.join(str(x) if x else '.' for x in row[c0:c1]))
