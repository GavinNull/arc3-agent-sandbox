
import json
from collections import Counter, deque

def load(path="last_grid.json"):
    return json.load(open(path))

def units(g):
    # global unit lattice offset 2 (rows/cols = 2 mod 3)
    U = {}
    for ur in range(21):
        for uc in range(21):
            r, c = 2+3*ur, 2+3*uc
            if r+2 < 64 and c+2 < 64:
                vals = [g[r+i][c+j] for i in range(3) for j in range(3)]
                v = Counter(vals).most_common(1)[0][0]
                U[(ur,uc)] = v
    return U

def analyze(g):
    U = units(g)
    bg = Counter(U.values()).most_common(1)[0][0]
    # shapes: connected components over non-bg non-8 cells of same color
    seen = set(); shapes = []
    for k,v in U.items():
        if v in (bg,8) or k in seen: continue
        comp = []; q = deque([k]); seen.add(k)
        while q:
            cur = q.popleft(); comp.append(cur)
            for d in ((1,0),(-1,0),(0,1),(0,-1)):
                n = (cur[0]+d[0], cur[1]+d[1])
                if n in U and n not in seen and U[n]==v:
                    seen.add(n); q.append(n)
        shapes.append({"color": v, "cells": sorted(comp)})
    nubs = sorted(k for k,v in U.items() if v==8)
    # assign nubs to adjacent shape
    for s in shapes:
        cs = set(s["cells"])
        s["nubs"] = [n for n in nubs if any((n[0]+d[0],n[1]+d[1]) in cs for d in ((1,0),(-1,0),(0,1),(0,-1)))]
    return bg, shapes, nubs

if __name__ == "__main__":
    g = load()
    bg, shapes, nubs = analyze(g)
    print("bg", bg)
    for s in shapes:
        print("color", s["color"], "n", len(s["cells"]), "bbox",
              min(s["cells"]), max(s["cells"]), "nubs", s["nubs"])
    print("all nubs", nubs)
