
import json
from analyze import load, analyze

DIRS = {(-1,0):"U",(1,0):"D",(0,-1):"L",(0,1):"R"}

def nub_dirs(shape):
    cs = set(shape["cells"])
    out = []
    for n in shape["nubs"]:
        for d,(name) in DIRS.items():
            b = (n[0]-d[0], n[1]-d[1])
            if b in cs:
                out.append((n, name))
                break
    return out

def rot_cw(cells, times):
    # rotate around origin; normalize later
    for _ in range(times):
        cells = [(c, -r) for r,c in cells]
    return cells

ROT_DIR = {"U":"R","R":"D","D":"L","L":"U"}  # CW

def plan(g=None):
    g = g or load()
    bg, shapes, _ = analyze(g)
    player = next(s for s in shapes if s["color"]==0)
    targets = [s for s in shapes if s["color"]!=0 and s["color"]!=3]
    pn = nub_dirs(player)
    if len(pn)!=2:
        print("player nubs weird", pn); return
    results = []
    opp = {"U":"D","D":"U","L":"R","R":"L"}
    for t in targets:
        tn = nub_dirs(t)
        for k in range(4):
            # rotate player nub positions & dirs (positions rotated about origin, relative offsets matter)
            (a,da),(b,db) = pn
            pa = rot_cw([a],k)[0]; pb = rot_cw([b],k)[0]
            rda = da; rdb = db
            for _ in range(k):
                rda = ROT_DIR[rda]; rdb = ROT_DIR[rdb]
            off = (pb[0]-pa[0], pb[1]-pa[1])
            for i in range(len(tn)):
                for j in range(len(tn)):
                    if i==j: continue
                    (ta,tda),(tb,tdb) = tn[i], tn[j]
                    if (tb[0]-ta[0], tb[1]-ta[1])==off and tda==opp[rda] and tdb==opp[rdb]:
                        results.append({"target": t["color"], "rot": k,
                                        "player_nubs_now": (a,b),
                                        "dock_at": (ta,tb)})
    for r in results: print(r)
    return results

if __name__=="__main__":
    plan()
