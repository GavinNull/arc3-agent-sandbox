"""Assembly solver in block units.

Input: shapes from analyze.py (run it, paste JSON lines, or import).
Each shape: body blocks, tab blocks (relative). Find rotation (0-3 CW) and
translation for each shape s.t. every tab coincides with exactly one tab of
another shape, and bodies+tabs otherwise disjoint.

Prints solutions: per shape rotation and block offset relative to anchor
(shape 0 at rot 0, offset (0,0), coordinates relative to its own origin).
"""
import json
import subprocess
import sys
from itertools import permutations
from pathlib import Path

SC = Path(__file__).resolve().parent


def rot_cw(cells):
    return [(c, -r) for r, c in cells]


def variants(shape):
    out = []
    body, tabs = shape["body_blocks"], shape["tab_blocks"]
    b, t = [tuple(x) for x in body], [tuple(x) for x in tabs]
    for k in range(4):
        out.append((k, sorted(b), sorted(t)))
        b, t = rot_cw(b), rot_cw(t)
    return out


def solve(shapes):
    n = len(shapes)
    vs = [variants(s) for s in shapes]
    sols = []

    def occupied(placed):
        body = {}
        tabs = {}
        for (k, b, t), (dr, dc) in placed:
            for r, c in b:
                body[(r + dr, c + dc)] = body.get((r + dr, c + dc), 0) + 1
            for r, c in t:
                tabs[(r + dr, c + dc)] = tabs.get((r + dr, c + dc), 0) + 1
        return body, tabs

    def ok(placed):
        body, tabs = occupied(placed)
        if any(v > 1 for v in body.values()):
            return False
        if any(k in tabs for k in body):
            return False
        if any(v > 2 for v in tabs.values()):
            return False
        return True

    def complete(placed):
        body, tabs = occupied(placed)
        return all(v == 2 for v in tabs.values())

    def rec(i, placed):
        if sols:
            return
        if i == n:
            if complete(placed):
                sols.append(list(placed))
            return
        # place shape i so at least one of its tabs meets an existing unmatched tab
        body, tabs = occupied(placed)
        open_tabs = [k for k, v in tabs.items() if v == 1]
        for var in vs[i]:
            k, b, t = var
            tried = set()
            for tr, tc in t:
                for otr, otc in open_tabs:
                    d = (otr - tr, otc - tc)
                    if d in tried:
                        continue
                    tried.add(d)
                    cand = placed + [(var, d)]
                    if ok(cand):
                        rec(i + 1, cand)
                        if sols:
                            return

    for order in permutations(range(1, n)):
        idx = [0] + list(order)
        vs_ord = [vs[i] for i in idx]
        # rec over vs_ord with shape0 fixed
        sols.clear()

        def rec2(j, placed):
            if sols:
                return
            if j == len(idx):
                if complete(placed):
                    sols.append((idx[:], list(placed)))
                return
            body, tabs = occupied(placed)
            open_tabs = [kk for kk, v in tabs.items() if v == 1]
            for var in vs_ord[j]:
                kk, b, t = var
                tried = set()
                for tr, tc in t:
                    for otr, otc in open_tabs:
                        d = (otr - tr, otc - tc)
                        if d in tried:
                            continue
                        tried.add(d)
                        cand = placed + [(var, d)]
                        if ok(cand):
                            rec2(j + 1, cand)
                            if sols:
                                return

        rec2(1, [(vs_ord[0][0], (0, 0))])
        if sols:
            idxs, placed = sols[0]
            return idxs, placed
    return None


def main():
    p = subprocess.run([sys.executable, str(SC / "analyze.py")],
                       capture_output=True, encoding="utf-8")
    shapes = [json.loads(l) for l in p.stdout.splitlines() if l.strip()]
    res = solve(shapes)
    if not res:
        print("NO SOLUTION")
        return
    idxs, placed = res
    for j, i in enumerate(idxs):
        (k, b, t), (dr, dc) = placed[j]
        print(json.dumps({"shape": i, "color": shapes[i]["color"],
                          "origin": shapes[i]["origin"],
                          "rot_cw": k, "block_offset": [dr, dc]}))


if __name__ == "__main__":
    main()
