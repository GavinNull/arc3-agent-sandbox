"""Compute per-shape rotation count and target pixel origin from solve.py output.

Target pixel for shape cell (r,c) after k CW rots and block offset (dr,dc):
pixel = anchor_origin + 3*(rot(r,c) + offset). Prints shape color, k,
target origin (min body pixel row/col) for the rotated shape.
"""
import json
import subprocess
import sys
from pathlib import Path

SC = Path(__file__).resolve().parent


def rot_cw(cells, k):
    for _ in range(k):
        cells = [(c, -r) for r, c in cells]
    return cells


def main():
    p = subprocess.run([sys.executable, str(SC / "analyze.py")],
                       capture_output=True, encoding="utf-8")
    shapes = [json.loads(l) for l in p.stdout.splitlines() if l.strip()]
    q = subprocess.run([sys.executable, str(SC / "solve.py")],
                       capture_output=True, encoding="utf-8")
    sol = [json.loads(l) for l in q.stdout.splitlines() if l.strip()]
    anchor = sol[0]
    a_or = shapes[anchor["shape"]]["origin"]
    for s in sol:
        sh = shapes[s["shape"]]
        body = [tuple(x) for x in sh["body_blocks"]]
        rb = rot_cw(body, s["rot_cw"])
        dr, dc = s["block_offset"]
        pix = [(a_or[0] + 3 * (r + dr), a_or[1] + 3 * (c + dc)) for r, c in rb]
        r0 = min(r for r, c in pix)
        c0 = min(c for r, c in pix)
        print(json.dumps({"color": sh["color"], "cur_origin": sh["origin"],
                          "rot_cw": s["rot_cw"], "target_origin": [r0, c0]}))


if __name__ == "__main__":
    main()
