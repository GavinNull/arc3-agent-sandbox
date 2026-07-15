
"""General assembly solver: place pieces so all nubs pair (coincide, opposite dirs)."""
from itertools import permutations

OPP = {"U":"D","D":"U","L":"R","R":"L"}
CW = {"U":"R","R":"D","D":"L","L":"U"}

def rot_pt(p, k):
    r, c = p
    for _ in range(k):
        r, c = c, -r
    return (r, c)

def rot_piece(piece, k):
    body = [rot_pt(p,k) for p in piece["body"]]
    nubs = [(rot_pt(p,k), _rot_dir(d,k)) for p,d in piece["nubs"]]
    return body, nubs

def _rot_dir(d,k):
    for _ in range(k): d = CW[d]
    return d

def translate(cells, t):
    return [(r+t[0], c+t[1]) for r,c in cells]

def solve(pieces, allow_open=False):
    """pieces: list of {body:[(r,c)], nubs:[((r,c),dir)]}. Returns placement list
    [(rot, (dr,dc))] such that all nubs pair up. Anchor = piece 0 (rot 0, t 0)."""
    n = len(pieces)
    # state: placements dict idx->(k, t); open nubs: set of (pos, dir); occupied body cells
    def place(idx, k, t):
        body, nubs = rot_piece(pieces[idx], k)
        return set(translate(body, t)), [(translate([p],t)[0], d) for p,d in nubs]

    import sys
    sys.setrecursionlimit(10000)

    def dfs(placed, occupied, open_nubs):
        if len(placed) == n:
            return dict(placed) if (allow_open or not open_nubs) else None
        for idx in range(n):
            if idx in placed: continue
            for k in range(4):
                body, nubs = rot_piece(pieces[idx], k)
                for (opos, od) in list(open_nubs):
                    for (npos, nd) in nubs:
                        if nd != OPP[od]: continue
                        t = (opos[0]-npos[0], opos[1]-npos[1])
                        b = set(translate(body, t))
                        if b & occupied: continue
                        mynubs = [((p[0]+t[0], p[1]+t[1]), d) for p,d in nubs]
                        # match nubs: each of mynubs either pairs an open nub (opposite dir) or stays open
                        newopen = set(open_nubs); ok = True
                        add = []
                        for (p,d) in mynubs:
                            if (p, OPP[d]) in newopen:
                                newopen.discard((p, OPP[d]))
                            elif p in occupied or any(p==q for q,_ in newopen):
                                ok = False; break
                            else:
                                add.append((p,d))
                        if not ok: continue
                        # nub cells shouldn't overlap new body? (nubs are extra cells)
                        if any(p in b for p,_ in add): continue
                        newopen |= set(add)
                        placed[idx] = (k, t)
                        res = dfs(placed, occupied | b, newopen)
                        if res: return res
                        del placed[idx]
            # try each unplaced piece only via open nubs; if none matched for any piece, fail
        return None

    # anchor piece 0
    body0, nubs0 = rot_piece(pieces[0], 0)
    res = dfs({0:(0,(0,0))}, set(body0), set(nubs0))
    return res

if __name__ == "__main__":
    A = {"body": [(4,4),(4,5),(5,4),(6,2),(6,3),(6,4),(7,2),(8,2),(8,3),(8,4),(9,4),(10,4),(10,5)],
         "nubs": [((4,6),"R"),((10,6),"R")]}
    B = {"body": [(4,11),(4,12),(4,13),(4,14),(4,15)],
         "nubs": [((3,15),"U"),((4,10),"L")]}
    C = {"body": [(10,9),(10,10),(10,11),(11,9),(11,11),(12,9),(12,11),(13,9),(13,11),(13,12),(13,13),(13,14),(14,9),(14,14),(15,9),(15,10),(15,11),(15,12),(15,13),(15,14)],
         "nubs": [((9,10),"U"),((14,15),"R")]}
    res = solve([A,B,C])
    print(res)
