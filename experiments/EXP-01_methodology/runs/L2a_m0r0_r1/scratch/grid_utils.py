"""Grid diffing / summarizing helpers. Pure stdlib."""


def nonzero_cells(grid):
    """Return sorted list of (row, col, val) for cells with value != 0."""
    out = []
    for r, row in enumerate(grid):
        for c, v in enumerate(row):
            if v != 0:
                out.append((r, c, v))
    return out


def grid_diff(g1, g2):
    """Return list of (row, col, old, new) where grids differ."""
    diffs = []
    for r in range(len(g1)):
        for c in range(len(g1[0])):
            if g1[r][c] != g2[r][c]:
                diffs.append((r, c, g1[r][c], g2[r][c]))
    return diffs


def value_counts(grid):
    counts = {}
    for row in grid:
        for v in row:
            counts[v] = counts.get(v, 0) + 1
    return counts
