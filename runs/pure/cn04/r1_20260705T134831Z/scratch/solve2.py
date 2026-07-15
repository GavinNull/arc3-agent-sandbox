"""General network solver: shapes with connectors (tabs/ends).

Enumerate rotations for each shape (anchor rot fixed), enumerate perfect
matchings of connectors (no same-shape pairs), propagate positions from
junction equations, check consistency, body disjointness, and grid bounds.
Junction: two connector blocks coincide. Optional direction opposition.
"""
import json
from itertools import product


def rotp(p, k):
    for _ in range(k):
        p = (p[1], -p[0])
    return p


def variants(shape):
    out = []
    for k in range(4):
        body = [rotp(tuple(b), k) for b in shape["body_blocks"]]
        tabs = [rotp(tuple(t), k) for t in shape["tab_blocks"]]
        dirs = [rotp(tuple(d), k) for d in shape["tab_dirs"]]
        out.append((body, tabs, dirs))
    return out


def solve(shapes, use_dirs=True, require_connected=False, bound=None):
    n = len(shapes)
    vs = [variants(s) for s in shapes]
    conns = []  # (shape_idx, tab_idx)
    for i, s in enumerate(shapes):
        for j in range(len(s["tab_blocks"])):
            conns.append((i, j))

    def matchings(items):
        if not items:
            yield []
            return
        a = items[0]
        for idx in range(1, len(items)):
            b = items[idx]
            if a[0] == b[0]:
                continue
            rest = items[1:idx] + items[idx + 1:]
            for m in matchings(rest):
                yield [(a, b)] + m

    sols = []
    for ks in product(*[range(4) if i else range(1) for i in range(n)]):
        geo = [vs[i][ks[i]] for i in range(n)]
        for m in matchings(conns):
            if use_dirs:
                bad = False
                for (i1, t1), (i2, t2) in m:
                    d1 = geo[i1][2][t1]
                    d2 = geo[i2][2][t2]
                    if (d1[0] + d2[0], d1[1] + d2[1]) != (0, 0):
                        bad = True
                        break
                if bad:
                    continue
            # propagate offsets: shape 0 at (0,0)
            off = {0: (0, 0)}
            pairs = list(m)
            changed = True
            okc = True
            while changed and okc:
                changed = False
                for (i1, t1), (i2, t2) in pairs:
                    p1 = geo[i1][1][t1]
                    p2 = geo[i2][1][t2]
                    if i1 in off and i2 not in off:
                        off[i2] = (off[i1][0] + p1[0] - p2[0], off[i1][1] + p1[1] - p2[1])
                        changed = True
                    elif i2 in off and i1 not in off:
                        off[i1] = (off[i2][0] + p2[0] - p1[0], off[i2][1] + p2[1] - p1[1])
                        changed = True
                    elif i1 in off and i2 in off:
                        if (off[i1][0] + p1[0], off[i1][1] + p1[1]) != (off[i2][0] + p2[0], off[i2][1] + p2[1]):
                            okc = False
                            break
            if not okc:
                continue
            if len(off) < n:
                if require_connected:
                    continue
                # place remaining clusters arbitrarily? skip for now
                continue
            # check overlaps
            from collections import Counter
            cnt = Counter()
            for i in range(n):
                b, t, d = geo[i]
                o = off[i]
                for r, c in b:
                    cnt[(r + o[0], c + o[1], "B")] += 1
                for r, c in t:
                    cnt[(r + o[0] , c + o[1], "T")] += 1
            ok = True
            allcells = Counter()
            for (r, c, kind), v in cnt.items():
                allcells[(r, c)] += v
            for (r, c), v in allcells.items():
                if v > 2:
                    ok = False
                if v == 2 and cnt.get((r, c, "T"), 0) != 2:
                    ok = False
            if not ok:
                continue
            sols.append((ks, dict(off), m))
            if len(sols) >= 20:
                return sols
    return sols


if __name__ == "__main__":
    import sys
    shapes = json.loads(sys.stdin.read())
    sols = solve(shapes)
    for s in sols[:5]:
        print(s)
    print(len(sols))
