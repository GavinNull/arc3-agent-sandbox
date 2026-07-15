import json,sys
from pathlib import Path
def load(f): return json.loads(Path(f).read_text())
def block(g,r,c,h=5,w=5):
    return tuple(tuple(1 if g[rr][cc]==5 else 0 for cc in range(c,c+w)) for rr in range(r,r+h))
def show(b):
    return '\n'.join(''.join('#' if v else '.' for v in row) for row in b)
def pairs(g):
    # top tiles: rows 5..9 interiors, left tile cols 13, right 23; second pair 36,46
    ps=[]
    for R in (5,14,23):
        for CL,CR in ((13,23),(36,46)):
            ps.append((block(g,R,CL),block(g,R,CR)))
    return ps
def word(g,r0,slots):
    return [block(g,r0,c) for c in slots]
if __name__=='__main__':
    g=load(sys.argv[1])
    ps=pairs(g)
    for i,(a,b) in enumerate(ps):
        print(f'--- pair {i}')
        A=a and show(a); B=show(b)
        for la,lb in zip(show(a).split('\n'),show(b).split('\n')): print(la,' ',lb)
    # middle word: rows 41-45, find slots
    cols=[c for c in range(64) if any(g[r][c]==5 for r in range(41,46))]
    print('middle cols',cols)
    # bottom word rows 52-56
    cols2=[c for c in range(64) if any(g[r][c]==5 for r in range(52,57))]
    print('bottom cols',cols2)
