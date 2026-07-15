from collections import deque
g=eval(open('scratch/f7.txt').read())
wall={(r,c) for r in range(64) for c in range(64) if g[r][c] in (6,7)}
haz={(r,c) for r in range(64) for c in range(64) if g[r][c]==8}
def rect(r,c,h,w): return frozenset((r+i,c+j) for i in range(h) for j in range(w))
doors={'e':rect(30,14,4,12),'c':rect(30,38,4,12)}
plates={'c':[rect(14,18,4,4)],'e':[rect(14,42,4,4),rect(42,18,4,4)]}
def acells(p,s=4): return rect(p[0],p[1],s,s)
import sys
CRUSH_OK = len(sys.argv)>1 and sys.argv[1]=='relax'
def openset(l,r,k):
    occ=acells(l)|acells(r)|acells(k,2)
    return frozenset(d for d in doors if any(occ&p for p in plates[d]))
def dest_ok(cells,od,solids):
    if cells&wall: return False
    for d,dc_ in doors.items():
        if d not in od and cells&dc_: return False
    if cells&solids: return False
    return True
def deadly(cells): return bool(cells&haz)
start=((22,18),(22,42),(43,31),'A')
prev={start:None}; q=deque([start]); sol=None
while q:
    s=q.popleft(); l,r,k,sel=s
    if l==r: sol=s; break
    od=openset(l,r,k)
    # click switch
    ns=(l,r,k,'K' if sel=='A' else 'A')
    if ns not in prev: prev[ns]=(s,'C'); q.append(ns)
    for a,(dr,dc) in (('1',(-1,0)),('2',(1,0)),('3',(0,1)),('4',(0,-1))):
        if sel=='A':
            nl=(l[0]+dr*4,l[1]+dc*4)
            cl=acells(nl)
            if not(0<=nl[0] and nl[0]+4<=64 and 0<=nl[1] and nl[1]+4<=64) or not dest_ok(cl,od,acells(k,2)): nl=l
            nr=(r[0]+dr*4,r[1]-dc*4)
            cr=acells(nr)
            if not(0<=nr[0] and nr[0]+4<=64 and 0<=nr[1] and nr[1]+4<=64) or not dest_ok(cr,od,acells(k,2)): nr=r
            if nl==l and nr==r: continue
            if deadly(acells(nl))or deadly(acells(nr)): continue
            nk=k
        else:
            nk=(k[0]+dr*4,k[1]+dc*4)
            ck=acells(nk,2)
            if not(0<=nk[0] and nk[0]+2<=64 and 0<=nk[1] and nk[1]+2<=64): continue
            if not dest_ok(ck,od,acells(l)|acells(r)): continue
            if deadly(ck): continue
            nl,nr=l,r
        nod=openset(nl,nr,nk)
        if not CRUSH_OK:
            bad=False
            for d,dcells in doors.items():
                if d not in nod and (acells(nl)&dcells or acells(nr)&dcells or acells(nk,2)&dcells): bad=True
            if bad: continue
        ns=(nl,nr,nk,sel)
        if ns not in prev: prev[ns]=(s,a); q.append(ns)
if sol:
    path=[]; t=sol
    while prev[t]: t,a=prev[t]; path.append(a)
    p=''.join(reversed(path))
    print(len(p),p,'meet',sol[0])
else: print('NO SOLUTION', len(prev))
