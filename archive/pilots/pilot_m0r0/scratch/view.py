import json, sys
from pathlib import Path

def load(f):
    return json.loads(Path(f).read_text())

def show(g, r0=0, r1=64, c0=0, c1=64):
    sym = {0:'.',5:'#',10:'@',11:'-',12:'='}
    for i in range(r0, min(r1, len(g))):
        print(f"{i:2d} " + ''.join(sym.get(g[i][j], str(g[i][j])[-1]) for j in range(c0, min(c1, len(g[i])))))

def diff(fa, fb):
    a, b = load(fa), load(fb)
    cells = [(i,j,a[i][j],b[i][j]) for i in range(len(a)) for j in range(len(a[0])) if a[i][j]!=b[i][j]]
    print(len(cells), "diff cells")
    for i,j,x,y in cells[:80]:
        print(i,j,x,'->',y)

if __name__ == '__main__':
    if sys.argv[1] == 'diff':
        diff(sys.argv[2], sys.argv[3])
    else:
        show(load(sys.argv[1]))
