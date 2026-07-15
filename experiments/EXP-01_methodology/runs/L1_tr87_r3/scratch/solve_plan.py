from itertools import product, permutations
from arc_agi import Arcade,OperationMode
from pathlib import Path

def num(n): return int(n[-1])
def delta(cur,want): return (want-cur)%7
def edits(k):
    return ['ACTION2']*k if k<=3 else ['ACTION1']*(7-k)
def route(n, offsets):
    need={i for i,k in enumerate(offsets) if k%7}
    pos=0; rem=frozenset(need-{0}); q=[(pos,rem,[])]; seen={(pos,rem)}
    while q:
        p,r,path=q.pop(0)
        if not r:
            order=[0]+[x for x in path if isinstance(x,int)]
            out=[]; p2=0; done=set()
            if 0 in need: out+=edits(offsets[0]); done.add(0)
            for a in path:
                out.append('ACTION4' if a==(p2+1)%n else 'ACTION3'); p2=a
                if p2 in need and p2 not in done: out+=edits(offsets[p2]); done.add(p2)
            return out
        for a in ((p-1)%n,(p+1)%n):
            nr=r-{a}; key=(a,nr)
            if key not in seen: seen.add(key); q.append((a,nr,path+[a]))

def normal(g):
    rules=[([s.name for s in a],[s.name for s in b]) for a,b in g.cifzvbcuwqe]
    src=[s.name for s in g.zvojhrjxxm]; dst=[]; i=0
    while i<len(src):
        for a,b in rules:
            if src[i:i+len(a)]==a: dst+=b; i+=len(a); break
        else: raise RuntimeError('no parse')
    cur=[num(s.name) for s in g.ztgmtnnufb]; want=[num(x) for x in dst]
    return [delta(a,b) for a,b in zip(cur,want)],want

def level5(g):
    R=[([num(s.name) for s in a],[num(s.name) for s in b]) for a,b in g.cifzvbcuwqe]
    src=[num(s.name) for s in g.zvojhrjxxm]; dst=[num(s.name) for s in g.ztgmtnnufb]
    best=None
    for L in range(1,6):
      for seq in product(range(len(R)),repeat=L):
        if sum(len(R[i][0]) for i in seq)!=len(src) or sum(len(R[i][1]) for i in seq)!=len(dst): continue
        off=[None]*(2*len(R)); si=di=0; ok=True
        for ri in seq:
          a,b=R[ri]; ka=delta(a[0],src[si]); kb=delta(b[0],dst[di])
          if any((x+ka-1)%7+1!=y for x,y in zip(a,src[si:si+len(a)])): ok=False; break
          if any((x+kb-1)%7+1!=y for x,y in zip(b,dst[di:di+len(b)])): ok=False; break
          for ix,k in ((2*ri,ka),(2*ri+1,kb)):
            if off[ix] is not None and off[ix]!=k: ok=False
            off[ix]=k
          si+=len(a); di+=len(b)
        if not ok: continue
        off=[0 if x is None else x for x in off]; plan=route(len(off),off)
        cand=(len(plan),off,seq,plan)
        if best is None or cand[0]<best[0]: best=cand
    return best

def level6(g):
    R=[([num(s.name) for s in a],[num(s.name) for s in b]) for a,b in g.cifzvbcuwqe]
    A=[0,2,4]; B=[1,3,5]; src=[num(s.name) for s in g.zvojhrjxxm]; dst=[num(s.name) for s in g.ztgmtnnufb]
    best=None
    for aseq in permutations(A):
      base=[None]*12; ok=True
      for j,ri in enumerate(aseq): base[2*ri]=delta(R[ri][0][0],src[j])
      for rhsks in product(range(7),repeat=3):
        off=base[:]; mids=[]
        for j,ri in enumerate(aseq):
          off[2*ri+1]=rhsks[j]; mids += [((x+rhsks[j]-1)%7)+1 for x in R[ri][1]]
        mp={}
        for x,y in zip(mids,dst):
          if x in mp and mp[x]!=y: ok=False; break
          mp[x]=y
        if not ok: ok=True; continue
        if len(mp)>3: continue
        keys=list(mp)
        for brs in permutations(B,len(keys)):
          oo=off[:]
          for x,ri in zip(keys,brs):
            oo[2*ri]=delta(R[ri][0][0],x); oo[2*ri+1]=delta(R[ri][1][0],mp[x])
          oo=[0 if x is None else x for x in oo]; plan=route(12,oo); cand=(len(plan),oo,aseq,tuple(zip(keys,brs)),plan)
          if best is None or cand[0]<best[0]: best=cand
    return best

root=Path(__file__).resolve().parents[1]/'environment_files'; env=Arcade(OperationMode.OFFLINE,str(root)).make('game_B'); g=env.game
allplans=[]
for li in range(6):
    if li: g._current_level_index=li; g.on_set_level(g.current_level)
    if li<3: off,want=normal(g); plan=route(len(off),off); meta=(off,want)
    elif li==3:
        # level 4 is fixed two-stage composition A->B->C
        mp1={a[0].name:b[0].name for a,b in g.cifzvbcuwqe if a[0].name[-2]=='A'}
        mp2={a[0].name:b[0].name for a,b in g.cifzvbcuwqe if a[0].name[-2]=='B'}
        want=[num(mp2[mp1[s.name]]) for s in g.zvojhrjxxm]; cur=[num(s.name) for s in g.ztgmtnnufb]
        off=[delta(a,b) for a,b in zip(cur,want)]; plan=route(len(off),off); meta=(off,want)
    elif li==4:
        z=level5(g); plan=z[-1]; meta=z[:-1]
    else:
        z=level6(g); plan=z[-1]; meta=z[:-1]
    print('L',li+1,'actions',len(plan),'meta',meta); print(' '.join(plan)); allplans.append(plan)
