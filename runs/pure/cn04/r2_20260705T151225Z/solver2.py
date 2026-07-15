
"""Solver v2: pieces with required nubs + optional sockets (black cells).
Sockets accept one nub; socket_dir_rule: "opp" (nub dir opposite socket ext dir) or "any".
All nubs must pair (nub-nub opposite coincide, or nub-socket)."""
OPP = {"U":"D","D":"U","L":"R","R":"L"}
CW = {"U":"R","R":"D","D":"L","L":"U"}

def rot_pt(p,k):
    r,c = p
    for _ in range(k): r,c = c,-r
    return (r,c)

def rot_dir(d,k):
    for _ in range(k): d = CW[d]
    return d

def rot_piece(piece,k):
    body = [rot_pt(p,k) for p in piece["body"]]
    nubs = [(rot_pt(p,k), rot_dir(d,k)) for p,d in piece["nubs"]]
    socks = [(rot_pt(p,k), rot_dir(d,k)) for p,d in piece.get("sockets",[])]
    return body, nubs, socks

def solve2(pieces, socket_rule="opp"):
    n = len(pieces)
    def dfs(placed, occupied, open_nubs, open_socks):
        if len(placed)==n:
            return dict(placed) if not open_nubs else None
        for idx in range(n):
            if idx in placed: continue
            for k in range(4):
                body, nubs, socks = rot_piece(pieces[idx],k)
                anchors = []
                for (opos,od) in open_nubs:
                    for (npos,nd) in nubs:
                        if nd==OPP[od]:
                            anchors.append((opos[0]-npos[0], opos[1]-npos[1]))
                    for (spos,sd) in socks:
                        if socket_rule=="any" or od==OPP[sd]:
                            anchors.append((opos[0]-spos[0], opos[1]-spos[1]))
                for (spos,sd) in open_socks:
                    for (npos,nd) in nubs:
                        if socket_rule=="any" or nd==OPP[sd]:
                            anchors.append((spos[0]-npos[0], spos[1]-npos[1]))
                for t in set(anchors):
                    b = set((r+t[0],c+t[1]) for r,c in body)
                    if b & occupied: continue
                    mynubs = [((p[0]+t[0],p[1]+t[1]), d) for p,d in nubs]
                    mysocks = [((p[0]+t[0],p[1]+t[1]), d) for p,d in socks]
                    newN = set(open_nubs); newS = set(open_socks); ok=True; addN=[]
                    for (p,d) in mynubs:
                        if (p,OPP[d]) in newN:
                            newN.discard((p,OPP[d]))
                        else:
                            sm = [s for s in newS if s[0]==p and (socket_rule=="any" or d==OPP[s[1]])]
                            if sm: newS.discard(sm[0])
                            elif p in occupied or any(p==q for q,_ in newN):
                                ok=False; break
                            else: addN.append((p,d))
                    if not ok: continue
                    addS=[]
                    for (p,d) in mysocks:
                        nm = [x for x in newN if x[0]==p and (socket_rule=="any" or x[1]==OPP[d])]
                        if nm: newN.discard(nm[0])
                        elif p in occupied: ok=False; break
                        else: addS.append((p,d))
                    if not ok: continue
                    if any(p in b for p,_ in addN): continue
                    newN |= set(addN); newS |= set(addS)
                    placed[idx]=(k,t)
                    res = dfs(placed, occupied|b, newN, newS)
                    if res: return res
                    del placed[idx]
        return None
    b0,n0,s0 = rot_piece(pieces[0],0)
    return dfs({0:(0,(0,0))}, set(b0), set(n0), set(s0))
