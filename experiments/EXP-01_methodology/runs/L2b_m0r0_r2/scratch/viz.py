HEX = "0123456789abcdef"


def render(grid):
    return "\n".join("".join(HEX[c] if c != 0 else "." for c in row) for row in grid)


def diff(g1, g2):
    """Return list of (row, col, old, new) for differing cells."""
    out = []
    for r in range(len(g1)):
        for c in range(len(g1[0])):
            if g1[r][c] != g2[r][c]:
                out.append((r, c, g1[r][c], g2[r][c]))
    return out


def diff_summary(g1, g2):
    d = diff(g1, g2)
    if not d:
        return "no change"
    rows = sorted(set(x[0] for x in d))
    cols = sorted(set(x[1] for x in d))
    vals_old = sorted(set(x[2] for x in d))
    vals_new = sorted(set(x[3] for x in d))
    return (f"{len(d)} cells changed; rows {min(rows)}-{max(rows)}; "
            f"cols {min(cols)}-{max(cols)}; old_vals={vals_old} new_vals={vals_new}")
