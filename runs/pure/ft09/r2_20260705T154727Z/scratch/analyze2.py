import gridenv
def runs(row):
    res=[]; cur=None
    for c,v in enumerate(row):
        if cur is None or v!=cur[2]:
            if cur: res.append(tuple(cur))
            cur=[c,c,v]
        else: cur[1]=c
    if cur: res.append(tuple(cur))
    return res

def dump(g):
    for r in range(64):
        rr=runs(g[r])
        if len(rr)>1:
            print(r, rr)

f = gridenv.reset()
lvl0=[(36,36),(36,44),(52,44),(36,52)]
lvl1=[(20,14),(20,22),(36,22),(20,30),(36,30),(20,46),(28,46)]
lvl2_try=[(22,6),(30,6),(38,6),(22,14),(30,22)]
for x,y in lvl0+lvl1+lvl2_try:
    f=gridenv.step('ACTION6',x=x,y=y)
print('final', f.state, f.levels_completed, f.action_count)
dump(f.grids[-1])
